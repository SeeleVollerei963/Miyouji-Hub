"""中枢运行时状态：日志环、离线队列、在线客户端、手机状态、订阅者。

线程模型：Flask 线程 / WebSocket 事件循环线程 / UDP 线程 / UI 主线程
共用本对象，均通过 RLock 保护；跨线程通知订阅者（UI）只发轻量消息。
"""
from __future__ import annotations

import hashlib
import json
import asyncio
import threading
import time
from collections import deque
from typing import Any, Callable

try:  # 顶层预热：天气模块必须在主线程/启动期导入一次
    from . import weather as weather_mod  # noqa: F401
except Exception:  # noqa: BLE001
    try:
        import weather as weather_mod  # type: ignore  # noqa: F401
    except Exception:  # noqa: BLE001
        weather_mod = None  # type: ignore


class Hub:
    def __init__(self, cfg: dict) -> None:
        self.cfg = cfg
        self.lock = threading.RLock()
        self.logs: deque = deque(maxlen=int(cfg.get("log_max", 100)))
        self.queue: deque = deque(maxlen=int(cfg.get("queue_size", 10)))
        self.clients_meta: dict[str, float] = {}
        self.game = str(cfg.get("active_game") or "genshin")
        self.clients: dict[str, dict] = {}
        self.listeners: list[Callable[[str, Any], None]] = []
        self.local_ip = ""
        self.ws_port = 0
        self.fatal: str | None = None
        self.stats = {
            "recv": 0,
            "dup": 0,
            "queue_dropped": 0,
            "sent": 0,
            "phone": None,      # dict: device / battery / wifi / resin...
            "resin": None,
            "bgi": None,        # "running" / "idle"
            "last_event": None,
            "started": time.time(),
            "miyoushe_ok_at": 0,
            "miyoushe_error": "",
            "max_resin": None,
            "tasks": "",
            "expedition": "",
            "starrail": {},
            "automation": {},
        }
        self._dedupe: dict[str, float] = {}

    # ---------- 日志 ----------
    def log(self, msg: str, level: str = "info") -> None:
        line = {"ts": time.time(), "level": level, "msg": msg}
        with self.lock:
            self.logs.append(line)
        self._append_file(line)
        self.notify("log", line)

    # ---------- 订阅 ----------
    def _log_path(self):
        import os
        from pathlib import Path as _P

        base = os.environ.get("LOCALAPPDATA") or str(_P.home())
        d = _P(base) / "MiYoujiHub" / "logs"
        try:
            d.mkdir(parents=True, exist_ok=True)
        except Exception:  # noqa: BLE001
            return None
        return d / ("hub-%s.log" % time.strftime("%Y%m%d"))

    def _append_file(self, line) -> None:
        try:
            p = self._log_path()
            if not p:
                return
            if p.exists() and p.stat().st_size > 2 * 1024 * 1024:
                return
            if isinstance(line, dict):
                ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(line.get("ts", time.time())))
                text = f"{ts} [{line.get('level', 'info')}] {line.get('msg', '')}"
            else:
                text = str(line)
            with open(p, "a", encoding="utf-8") as fh:
                fh.write(text + "\n")
        except Exception:  # noqa: BLE001
            pass

    def clear_logs(self) -> int:
        """清空中枢侧日志历史（UI 清空时调用）。"""
        with self.lock:
            n = len(self.logs)
            self.logs.clear()
        return n

    def subscribe(self, fn: Callable[[str, Any], None]) -> None:
        self.listeners.append(fn)

    def envelope(self, msg: dict) -> dict:
        """所有下发 JSON 统一带 game 标识，便于手机端按游戏分流。"""
        if isinstance(msg, dict) and "game" not in msg:
            msg = dict(msg)
            msg["game"] = self.game
        return msg

    def notify(self, kind: str, payload: Any) -> None:
        for fn in list(self.listeners):
            try:
                fn(kind, payload)
            except Exception:
                pass

    # ---------- Webhook 入站 ----------
    @staticmethod
    def _normalize(data: dict) -> dict:
        etype = str(data.get("type") or data.get("event") or "bgi")
        title = str(data.get("title") or data.get("name") or etype)
        body = data.get("message") or data.get("text") or data.get("content") or ""
        if not isinstance(body, str):
            body = json.dumps(body, ensure_ascii=False)
        ts = data.get("timestamp") or data.get("time") or time.time()
        return {
            "id": hashlib.sha1(f"{etype}|{title}|{body}|{ts}".encode("utf-8")).hexdigest()[:12],
            "type": etype,
            "kind": etype,       # 兼容手机端 BridgeEvent.kind 字段命名
            "title": title,
            "body": body[:2000],
            "ts": ts,
            "source": "bettergi",
            "game": "genshin",
            "priority": str(data.get("priority") or "normal").lower(),
        }

    def _dedupe_key(self, ev: dict) -> str:
        raw = f"{ev['type']}|{ev['title']}|{ev['body']}"
        return hashlib.sha1(raw.encode("utf-8")).hexdigest()

    def ingest(self, data: dict) -> dict:
        ev = self._normalize(data)
        window = float(self.cfg.get("dedupe_window", 5.0))
        now = time.time()
        key = self._dedupe_key(ev)
        with self.lock:
            self.stats["recv"] += 1
            last = self._dedupe.get(key)
            if last is not None and now - last <= window:
                self.stats["dup"] += 1
                self.log(f"去重丢弃 {ev['type']}: {ev['title']}", "dup")
                return {"duplicate": True, "queued": len(self.queue)}
            self._dedupe[key] = now
            # 清理过期去重项
            if len(self._dedupe) > 256:
                self._dedupe = {k: v for k, v in self._dedupe.items() if now - v <= window}
            clients = len(self.clients)
        self.stats["last_event"] = ev
        phone = self.stats.get("phone") or {}
        pass_list = tuple(str(x).upper() for x in (self.cfg.get("low_power_pass") or ["DEVICE.", "BRIDGE_", "KIOSK_"]))
        ev_type = str(ev.get("type") or "").upper()
        must_pass = any(ev_type.startswith(pref) for pref in pass_list)
        if phone.get("low_power") and not must_pass and ev.get("priority") != "high":
            with self.lock:
                if len(self.queue) == self.queue.maxlen:
                    self.stats["queue_dropped"] += 1
                self.queue.append(ev)
                qn = len(self.queue)
            self.log(f"手机低电量，暂缓推送 {ev['type']}: {ev['title']}（暂存 {qn}）", "queue")
            return {"duplicate": False, "deferred": True, "queued": qn, "clients": clients}
        if clients:
            self.broadcast({"type": "event", "event": ev})
            self.log(f"转发 {ev['type']}: {ev['title']}")
        else:
            with self.lock:
                if len(self.queue) == self.queue.maxlen:
                    self.stats["queue_dropped"] += 1
                self.queue.append(ev)
                qn = len(self.queue)
            self.log(f"手机离线，入队 {ev['type']}: {ev['title']}（队列 {qn}）", "queue")
        return {"duplicate": False, "queued": len(self.queue), "clients": clients}

    # ---------- 队列 ----------
    def clear_queue(self) -> int:
        """清空离线队列，返回被清掉的条数。"""
        with self.lock:
            n = len(self.queue)
            self.queue.clear()
        return n

    def take_queue(self) -> list[dict]:
        with self.lock:
            items = list(self.queue)
            self.queue.clear()
            return items


    # ---------- 星铁 ----------
    def starrail_state(self) -> dict:
        return self.stats.get("starrail") or {}

    def set_starrail(self, data: dict) -> None:
        with self.lock:
            self.stats["starrail"] = dict(data or {})
            self.stats["starrail"]["at"] = time.time()
        self.stats["starrail"] = self.stats["starrail"]
        self.notify("starrail", self.stats["starrail"])

    def refresh_starrail(self) -> None:
        import threading

        def work() -> None:
            try:
                from app import task_miyoushe

                data = task_miyoushe.fetch_starrail(self.cfg)
                if data.get("error"):
                    self.log(f"星铁便笺拉取失败：{data['error']}", "warn")
                    with self.lock:
                        self.stats["starrail"] = {"error": data["error"], "at": time.time()}
                else:
                    self.set_starrail(data)
                    self.log(
                        f"星铁便笺已更新：开拓力 {data.get('power')}/{data.get('power_max')}",
                        "info",
                    )
            except Exception as e:  # noqa: BLE001
                self.log(f"星铁便笺异常：{e!r}", "error")

        threading.Thread(target=work, daemon=True).start()

    def set_automation(self, game: str, title: str, content: str) -> None:
        with self.lock:
            self.stats.setdefault("automation", {})[game] = {
                "title": title,
                "content": content,
                "at": time.time(),
            }
            try:
                last = self.cfg.setdefault("automation_last", {})
                last[game] = dict(self.stats["automation"][game])
                from . import config as _config
                _config.save(self.cfg)
            except Exception:
                pass
        self.notify("automation", {"game": game, "title": title, "content": content})

    # ---------- 客户端 ----------
    def touch_client(self, device: str) -> None:
        """记录设备最后一次上行时间，用于弱网判定。"""
        with self.lock:
            self.clients_meta[device] = time.time()

    def client_age(self, device: str) -> float:
        with self.lock:
            ts = self.clients_meta.get(device, 0.0)
        return max(0.0, time.time() - ts) if ts else 0.0

    def bind_device(self, device: str) -> None:
        """新设备接入时清掉上一台设备残留的标签，避免中枢显示旧机型。"""
        with self.lock:
            phone = dict(self.stats.get("phone") or {})
            if phone.get("device") and phone.get("device") != device:
                phone = {"device": device}
            elif not phone.get("device"):
                phone["device"] = device
            phone["connected"] = True
            self.stats["phone"] = phone

    def add_client(self, device: str, loop, queue, ws=None) -> None:
        with self.lock:
            self.clients[device] = {"loop": loop, "queue": queue, "since": time.time(), "ws": ws}
            # 保留低电量/电量等既有状态，否则重连瞬间会把「低电量」标志冲掉，导致暂缓事件不再补发。
            phone = dict(self.stats.get("phone") or {})
            phone.update({"device": device, "connected": True})
            self.stats["phone"] = phone
        self.log(f"手机已连接: {device}")
        self._update_online()

    def set_game(self, game: str) -> int:
        """切换当前游戏并向在线手机广播 game 帧（手机端据此切主题）。"""
        self.game = game
        msg = json.dumps({"type": "game", "game": game, "ts": time.time()}, ensure_ascii=False)
        with self.lock:
            items = list(self.clients.items())
        n = 0
        for device, meta in items:
            ws, loop = meta.get("ws"), meta.get("loop")
            if ws is None or loop is None:
                continue
            try:
                async def _send(_ws=ws, _m=msg) -> None:
                    await _ws.send(_m)

                asyncio.run_coroutine_threadsafe(_send(), loop)
                n += 1
            except Exception:  # noqa: BLE001
                pass
        return n

    def request_phone_status(self) -> int:
        """向在线手机请求一次状态快照（电量/网络/树脂/BGI）。"""
        with self.lock:
            items = list(self.clients.items())
        n = 0
        for device, meta in items:
            ws = meta.get("ws")
            loop = meta.get("loop")
            if ws is None or loop is None:
                continue
            try:
                async def _send(_ws=ws) -> None:
                    await _ws.send(json.dumps({"type": "status_query"}, ensure_ascii=False))

                asyncio.run_coroutine_threadsafe(_send(), loop)
                n += 1
            except Exception:  # noqa: BLE001
                pass
        return n

    def kick_clients(self) -> int:
        """主动断开所有手机连接（服务端 close），返回被断开的数量。"""
        with self.lock:
            items = list(self.clients.items())
            self.clients.clear()
        n = 0
        for device, meta in items:
            ws = meta.get("ws")
            loop = meta.get("loop")
            if ws is not None and loop is not None:
                try:
                    asyncio.run_coroutine_threadsafe(ws.close(code=4001, reason="kicked by hub"), loop)
                    n += 1
                except Exception:  # noqa: BLE001
                    pass
            self.log(f"已主动断开手机：{device}", "warn")
        self._update_online()
        return n

    def remove_client(self, device: str) -> None:
        with self.lock:
            self.clients.pop(device, None)
            phone = dict(self.stats["phone"] or {})
            phone["device"] = device
            phone["connected"] = bool(self.clients)
            self.stats["phone"] = phone
        self.log(f"手机断开: {device}", "warn")
        self._update_online()

    def _update_online(self) -> None:
        online = bool(self.clients)
        with self.lock:
            phone = dict(self.stats["phone"] or {})
            phone["connected"] = online
            self.stats["phone"] = phone
        self.notify("status", dict(self.stats))

    def broadcast(self, msg: dict) -> int:
        with self.lock:
            targets = list(self.clients.items())
        sent = 0
        for device, c in targets:
            try:
                c["loop"].call_soon_threadsafe(c["queue"].put_nowait, msg)
                sent += 1
            except Exception:
                pass
        if sent:
            with self.lock:
                self.stats["sent"] += 1
        return sent

    def push_weather(self, force: bool = False) -> int:
        """取 MSN 天气并广播给手机；手机不再自己取，保证两端数字一致。"""
        city = str(self.cfg.get("weather_city") or "天水市")
        data = weather_mod.fetch(city, force=force)
        if not data:
            self.log("天气拉取失败（MSN），本轮跳过", "warn")
            return 0
        n = self.broadcast({"type": "weather", "weather": data})
        place, cond, temp = data.get("place"), data.get("condition"), data.get("temp")
        self.log(f"天气已下发：{place} {cond} {temp}℃ → {n} 台")
        return n

    # ---------- 手机上报 ----------
    def update_phone(self, payload: dict) -> None:
        with self.lock:
            phone = dict(self.stats["phone"] or {})
            was_low = bool(phone.get("low_power"))
            phone.update(payload or {})
            phone["connected"] = bool(self.clients)
            phone["at"] = time.time()
            self.stats["phone"] = phone
            if payload.get("resin") is not None:
                self.stats["resin"] = payload.get("resin")
            if payload.get("bgi") is not None:
                self.stats["bgi"] = payload.get("bgi")
        self.notify("status", dict(self.stats))
        if was_low and not bool(payload.get("low_power")):
            # 手机仍在线：立刻补发；若此刻没有客户端，留在队列等 hello 一起补发，避免静默丢事件。
            if self.clients:
                items = self.take_queue()
                for ev in items:
                    self.broadcast({"type": "event", "event": ev})
                if items:
                    self.log(f"电量恢复，补发暂缓事件 {len(items)} 条")
            else:
                self.log("电量恢复，但手机不在线：暂缓事件保留在队列等待重连补发")

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "stats": dict(self.stats),
                "clients": list(self.clients),
                "queue": len(self.queue),
                "ws_port": self.ws_port,
                "local_ip": self.local_ip,
                "logs": list(self.logs),
                "fatal": self.fatal,
            }
