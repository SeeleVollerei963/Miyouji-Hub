"""WebSocket 服务：动态端口（0）、Token + 设备白名单、离线队列补发。"""
from __future__ import annotations

import asyncio
import json
import threading
import time
from urllib.parse import parse_qs, urlparse

from websockets.asyncio.server import serve

from . import config as config_mod
from . import __version__
from . import updater
from .version import VERSION_CODE as version_code, MIN_SUPPORTED as min_supported, MIN_SUPPORTED_CODE as min_supported_code


class _EncConn:
    """应用层加密连接代理：发送/接收都走 AES-GCM（明文帧仍兼容）。"""

    def __init__(self, conn, token: str, enabled: bool) -> None:
        self._conn = conn
        self._token = token
        self._enabled = enabled

    async def send(self, data):
        if self._enabled and isinstance(data, str):
            from . import crypto

            data = crypto.encrypt(self._token, data)
        return await self._conn.send(data)

    def __aiter__(self):
        return self._iter()

    async def _iter(self):
        from . import crypto

        async for raw in self._conn:
            if isinstance(raw, str) and raw.startswith(crypto.PREFIX):
                try:
                    yield crypto.decrypt(self._token, raw)
                except Exception:  # noqa: BLE001
                    continue
            else:
                yield raw

    def __getattr__(self, name):
        return getattr(self._conn, name)


_FAILS: dict[str, list] = {}  # ip -> [连续失败次数, 解封时间]


class WSServer:
    def __init__(self, hub, cfg) -> None:
        self.hub = hub
        self.cfg = cfg
        self.loop: asyncio.AbstractEventLoop | None = None
        self.server = None
        self.ready = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self, wait: float = 8.0) -> bool:
        self._thread = threading.Thread(target=self._run, name="hub-ws", daemon=True)
        self._thread.start()
        return self.ready.wait(wait)

    def _run(self) -> None:
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self._main())
        except Exception as exc:
            self.hub.log(f"WebSocket 服务异常: {exc}", "error")
        finally:
            try:
                self.loop.close()
            except Exception:
                pass

    async def _main(self) -> None:
        self.server = await serve(
            self._handler,
            self.cfg.get("ws_host", "0.0.0.0"),
            int(self.cfg.get("ws_port", 0)),
            logger=None,
            ping_interval=15,
            ping_timeout=30,
        )
        port = self.server.sockets[0].getsockname()[1]
        self.hub.ws_port = port
        self.hub.log(f"WebSocket 已启动：0.0.0.0:{port}（动态端口）")
        self.ready.set()
        await self.server.serve_forever()

    def _path(self, conn) -> str:
        try:
            return conn.request.path
        except Exception:
            return "/"

    async def _handler(self, conn) -> None:
        path = self._path(conn)
        qs = parse_qs(urlparse(path).query)
        token = (qs.get("token") or [""])[0]
        device = ((qs.get("device") or ["phone"])[0] or "phone")[:32].strip() or "phone"
        _addr = getattr(conn, "remote_address", ("?", 0))
        peer = f"{_addr[0]}:{_addr[1]}" if isinstance(_addr, tuple) and len(_addr) >= 2 else str(_addr)
        ip = str(_addr[0]) if isinstance(_addr, tuple) and _addr else "?"

        # 1) 连续失败封禁（防暴力猜 Token）
        now = time.time()
        rec = _FAILS.get(ip)
        if rec and rec[1] > now:
            self.hub.log(f"拒绝连接（{ip} 连续鉴权失败，封禁中）", "warn")
            try:
                await conn.close(code=4003, reason="banned")
            except Exception:
                pass
            return

        # 2) 可选 IP 前缀白名单
        allow = [str(x) for x in (self.cfg.get("lan_allow") or [])]
        if allow and not any(ip.startswith(pre) for pre in allow):
            self.hub.log(f"拒绝连接（IP 不在白名单）：{ip}", "warn")
            try:
                await conn.close(code=4003, reason="ip not allowed")
            except Exception:
                pass
            return

        if token != str(self.cfg.get("token", "")):
            rec = _FAILS.get(ip, [0, 0.0])
            rec[0] += 1
            if rec[0] >= int(self.cfg.get("ws_bad_tries", 5)):
                rec = [0, now + int(self.cfg.get("ws_ban_seconds", 600))]
                self.hub.log(f"{ip} 连续鉴权失败，封禁 {self.cfg.get('ws_ban_seconds', 600)} 秒", "warn")
            _FAILS[ip] = rec
            self.hub.log(f"拒绝连接（Token 错误）：{peer}", "warn")
            try:
                await conn.send(json.dumps({"type": "error", "error": "bad_token"}))
                await conn.close(code=4003, reason="bad token")
            except Exception:
                pass
            return
        _FAILS.pop(ip, None)

        enc_on = bool(self.cfg.get("ws_encrypt", True))
        conn = _EncConn(conn, str(token), enc_on)

        wl = [str(x) for x in (self.cfg.get("whitelist") or [])]
        if wl and device not in wl:
            if not self.cfg.get("auto_whitelist", True):
                self.hub.log(f"拒绝连接（设备不在白名单）：{device} / {peer}", "warn")
                try:
                    await conn.send(json.dumps({"type": "error", "error": "device_not_allowed"}))
                    await conn.close(code=4003, reason="device not allowed")
                except Exception:
                    pass
                return
            wl.append(device)
            self.cfg["whitelist"] = wl
            config_mod.save(self.cfg)
            self.hub.log(f"新设备加入白名单：{device}")

        # 记住最近一次手机侧 IP：UDP 广播丢失时用它做单播兜底
        if ip and not ip.startswith("127.") and not device.upper().startswith("PC"):
            if self.cfg.get("last_phone_ip") != ip:
                self.cfg["last_phone_ip"] = ip
                try:
                    config_mod.save(self.cfg)
                except Exception:
                    pass
                self.hub.log(f"记录手机来源 IP：{ip}")

        q: asyncio.Queue = asyncio.Queue(maxsize=64)
        self.hub.bind_device(device)
        self.hub.add_client(device, asyncio.get_running_loop(), q, conn)

        try:
            await conn.send(json.dumps(self.hub.envelope({
                "type": "hello",
                "proto": 2,
                "enc": "aes-gcm" if enc_on else "",
                "hub": self.cfg.get("hub_name", "Miyouji"),
                "version": __version__,
                "version_code": version_code,
                "min_hub": min_supported,
            "min_hub_code": min_supported_code,
                "min_phone_code": int(self.cfg.get("min_phone_code") or 0),
                "min_phone_name": str(self.cfg.get("min_phone_name") or ""),
                "app": (updater.fetch_app_info() or None),
                "server_time": time.time(),
            }), ensure_ascii=False))

            pending = self.hub.take_queue()
            for ev in pending:
                await conn.send(json.dumps(self.hub.envelope({"type": "event", "event": ev}), ensure_ascii=False))
            if pending:
                self.hub.log(f"补发离线消息 {len(pending)} 条")

            snap = self.hub.snapshot()
            # 连上就推一次天气：手机端以中枢下发为准，避免两端数字不一致。
            threading.Thread(target=self.hub.push_weather, kwargs={"force": True}, daemon=True).start()
            status = dict(snap["stats"])
            status.setdefault("miyoushe", {
                "uid": str(self.cfg.get("miyoushe_uid") or ""),
                "server": str(self.cfg.get("miyoushe_server") or ""),
                "ok": bool(self.cfg.get("miyoushe_ok_at")),
                "error": str(self.cfg.get("miyoushe_error") or ""),
            })
            await conn.send(json.dumps(self.hub.envelope({"type": "status", "status": status}), ensure_ascii=False))

            async def sender() -> None:
                while True:
                    msg = await q.get()
                    await conn.send(json.dumps(self.hub.envelope(msg), ensure_ascii=False))

            async def receiver() -> None:
                async for raw in conn:
                    try:
                        msg = json.loads(raw)
                    except Exception:
                        continue
                    if isinstance(msg, dict):
                        self.hub.touch_client(device)
                        self._on_message(device, msg)
                        if msg.get("type") in ("phone_status", "status"):
                            try:
                                raw_code = msg.get("app_version_code")
                                if raw_code in (None, ""):
                                    phone_obj = msg.get("phone") or {}
                                    raw_code = phone_obj.get("app_version_code") if isinstance(phone_obj, dict) else None
                                code = int(raw_code or 0)
                            except (TypeError, ValueError):
                                code = 0
                            min_code = int(self.cfg.get("min_phone_code") or 0)
                            if min_code and code and code < min_code:
                                self.hub.log(
                                    f"手机端版本过低（{code} < {min_code}），已断开并提示更新", "warn"
                                )
                                try:
                                    await conn.send(json.dumps({
                                        "type": "need_update",
                                        "min_code": min_code,
                                        "min_name": str(self.cfg.get("min_phone_name") or ""),
                                        "reason": "通信协议已升级，请更新手机端后再连接",
                                    "url": "https://github.com/SeeleVollerei963/Miyouji-Hub/releases/latest",
                                    }, ensure_ascii=False))
                                    await conn.close(code=4001, reason="phone version too old")
                                except Exception:  # noqa: BLE001
                                    pass
                                break

            tasks = [asyncio.create_task(sender()), asyncio.create_task(receiver())]
            try:
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for t in tasks:
                    t.cancel()
        except Exception as exc:
            self.hub.log(f"连接异常：{type(exc).__name__}: {exc}", "warn")
        finally:
            self.hub.remove_client(device)

    def _on_message(self, device: str, msg: dict) -> None:
        mtype = msg.get("type")
        if mtype in ("phone_status", "status"):
            payload = msg.get("phone") or msg.get("status") or msg.get("data") or {}
            if isinstance(payload, dict):
                self.hub.update_phone(dict(payload, device=device))
        elif mtype == "resin":
            self.hub.update_phone({"resin": msg.get("resin"), "device": device})
        elif mtype == "bgi":
            self.hub.update_phone({"bgi": msg.get("state") or msg.get("bgi"), "device": device})
        elif mtype == "unlock_ack":
            self.hub.log("手机已确认强制解锁", "warn")
        elif mtype == "pong":
            pass
        elif mtype == "update_query":
            info = updater.fetch_app_info()
            self.hub.broadcast({"type": "update_info", "app": info or {}})
