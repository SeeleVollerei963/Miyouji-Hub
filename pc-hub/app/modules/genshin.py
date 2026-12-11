"""米游社实时便笺（dailyNote）拉取。

- 签名参数（salt / app_version）统一由 app.miyoushe_ds 提供，可在 config.json 覆盖，
  米哈游暗改时只改配置、无需重新打包（规格要求）。
- 轮询 15 分钟 ± miyoushe_jitter_sec（默认 60 秒）随机抖动，避免固定节拍被风控。
- 1034 限流：立刻暂停 miyoushe_cooldown_sec（默认 10 分钟，连续触发 10/20/30 分钟）；
- -100 Cookie 失效：通过 WebSocket 通知手机端弹「请重新绑定」。
- 网络类失败做 2 次短重试，再记错误状态。
"""
from __future__ import annotations

import hashlib
import json
import random
import string
import threading
import time
import hashlib
import random
import urllib.error
import urllib.request
import uuid

from app.modules.cookie import parse_cookie

from app.miyoushe_ds import (  # noqa: E402
    DS_SALT_DEFAULT,
    DS_SALTS,
    app_version_of,
    ds_header,
    ds_salt_of,
    ds_sign,
    salt_of,
)

DS_SALT_5 = DS_SALTS[0]
APP_VERSION = app_version_of({})
DAILY_NOTE_URL = "https://api-takumi-record.mihoyo.com/game_record/app/genshin/api/dailyNote"


def _make_ds(query: str, salt: str) -> str:
    """米游社 DS 签名：t,r 随机 + md5(salt&t&r&b&q)。"""
    return ds_sign(query, salt=salt)

RETRIES = 2
RETRY_DELAY = 5.0
# 探测时相邻请求的最小间隔：米游社对突发请求很敏感，连续几个同源请求就可能回 1034
PROBE_GAP = 1.2
# 1034 冷却（秒）：规格要求"立刻暂停 10 分钟"；连续触发 10/20/30 分钟封顶
COOLDOWN_BASE_SEC = 600


def _cooldown_seconds(cfg, hits: int) -> float:
    base = float((cfg or {}).get("miyoushe_cooldown_sec") or COOLDOWN_BASE_SEC)
    factor = (1, 2, 3)[min(max(int(hits), 0), 2)]
    return min(1800.0, base * factor)


def _salt(cfg) -> str:
    return salt_of(cfg)


def _app_version(cfg) -> str:
    return app_version_of(cfg)


def _ds(cfg) -> str:
    return ds_header(cfg)


def _headers(cfg) -> dict:
    cookie = (cfg.get("miyoushe_cookie") or "").strip()
    device = cfg.get("device_id") or cfg.setdefault("device_id", uuid.uuid4().hex)
    ver = _app_version(cfg)
    ua = (
        "Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36 (KHTML, like Gecko) "
        f"Version/4.0 Chrome/99.0 Mobile Safari/537.36 miHoYoBBS/{ver}"
    )
    return {
        "DS": _ds(cfg),
        "x-rpc-app_version": ver,
        "x-rpc-client_type": "5",
        "x-rpc-device_id": device,
        "x-rpc-language": "zh-cn",
        "Cookie": cookie,
        "User-Agent": ua,
        "Referer": "https://app.mihoyo.com",
    }


def fetch_daily_note(cfg, timeout: float = 8.0) -> dict:
    uid = (cfg.get("miyoushe_uid") or "").strip()
    server = (cfg.get("miyoushe_server") or "cn_gf01").strip()
    query = f"role_id={uid}&server={server}"
    url = f"{DAILY_NOTE_URL}?{query}"
    headers = _headers(cfg)
    headers["DS"] = _make_ds(query, str(cfg.get("miyoushe_ds_salt") or DS_SALT_DEFAULT))
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))



def _cookie_variants(cfg) -> list[tuple[str, str]]:
    """返回 [(说明, Cookie 值)]：用户整串优先，其次 v2 组合、旧键组合。"""
    uid = (cfg.get("miyoushe_uid") or "").strip()
    # 优先使用单独字段，缺失时从已保存的 Cookie 串里解析（兼容旧配置）
    parsed = parse_cookie(str(cfg.get("miyoushe_cookie") or ""))
    ltuid = (cfg.get("miyoushe_ltuid") or "").strip() or parsed.get("ltuid", "") or uid
    ltoken = (cfg.get("miyoushe_ltoken") or "").strip() or parsed.get("ltoken", "")
    lmid = (cfg.get("miyoushe_ltmid") or "").strip() or parsed.get("ltmid", "")
    ctok = (cfg.get("miyoushe_cookie_token") or "").strip() or parsed.get("cookie_token", "")
    raw = (cfg.get("miyoushe_raw_cookie") or "").strip()
    out: list[tuple[str, str]] = []
    if raw:
        out.append(("整串 Cookie", raw))
    if ltuid and ltoken:
        v2 = f"ltuid_v2={ltuid}; ltoken_v2={ltoken}; account_id={uid or ltuid}"
        if lmid:
            v2 += f"; ltmid_v2={lmid}"
        out.append(("v2 键组", v2))
        legacy = f"ltuid={ltuid}; ltoken={ltoken}; account_id={uid or ltuid}"
        if ctok:
            legacy += f"; cookie_token={ctok}"
        out.append(("旧键组", legacy))
    return out


ROLES_URL = "https://api-takumi.mihoyo.com/binding/api/getUserGameRolesByCookie?game_biz=hk4e_cn"


def fetch_roles(cfg, cookie: str, timeout: float = 6.0) -> list[dict]:
    """用 Cookie 查绑定角色，返回 [{uid, region, nickname}]。"""
    headers = _headers(cfg)
    headers["Cookie"] = cookie
    headers["DS"] = _ds(cfg)
    req = urllib.request.Request(ROLES_URL, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if int(data.get("retcode", -1)) != 0:
        raise RuntimeError(f"retcode={data.get('retcode')} {data.get('message')}")
    out: list[dict] = []
    for item in ((data.get("data") or {}).get("list") or []):
        if str(item.get("game_biz", "")).startswith("hk4e"):
            out.append({
                "uid": str(item.get("game_uid") or "").strip(),
                "region": str(item.get("region") or "cn_gf01").strip(),
                "nickname": str(item.get("nickname") or "").strip(),
            })
    return out


def probe_daily_note(cfg, timeout: float = 6.0) -> tuple[dict | None, str]:
    """多组合探测：先用 Cookie 反查绑定角色（拿对 UID/区服），再逐区/逐盐值取便笺。"""
    typed_uid = (cfg.get("miyoushe_uid") or "").strip()
    typed_server = (cfg.get("miyoushe_server") or "cn_gf01").strip()
    variants = _cookie_variants(cfg)
    if not variants:
        return None, "未填写 Cookie"
    seen: list[str] = []
    sent = 0  # 本轮已发出的请求数，用于拉开发射间隔

    variants = variants[:2]
    for idx, (label, cookie) in enumerate(variants):
        roles: list[dict] = []
        try:
            if sent:
                time.sleep(PROBE_GAP)
            sent += 1
            roles = fetch_roles(cfg, cookie, timeout=timeout)
            if roles:
                cfg["miyoushe_uid"] = roles[0]["uid"]
                cfg["miyoushe_server"] = roles[0]["region"]
                cfg["miyoushe_nickname"] = roles[0]["nickname"]
        except Exception as exc:  # noqa: BLE001
            note = f"{label} 角色查询失败：{type(exc).__name__}"
            if note not in seen:
                seen.append(note)

        targets = roles[:1] or [{"uid": typed_uid, "region": typed_server}]
        for target in targets:
            uid = target["uid"]
            if not uid:
                continue
            # 角色反查成功时以返回区服为准，不再扫其他区服（每多扫一个区服就多一串请求，容易触发 1034）
            if roles:
                servers = [target["region"]]
            else:
                servers = [target["region"]] + [x for x in ("cn_gf01", "cn_qd01") if x != target["region"]]
            for sv in servers:
                query = f"role_id={uid}&server={sv}"
                for salt in DS_SALTS:
                    if sent:
                        time.sleep(PROBE_GAP)
                    sent += 1
                    try:
                        headers = _headers(cfg)
                        headers["Cookie"] = cookie
                        headers["DS"] = _make_ds(query, salt)
                        req = urllib.request.Request(
                            f"{DAILY_NOTE_URL}?{query}", headers=headers, method="GET"
                        )
                        with urllib.request.urlopen(req, timeout=timeout) as resp:
                            data = json.loads(resp.read().decode("utf-8"))
                        rc = int(data.get("retcode", -1))
                        if rc == 0:
                            cfg["miyoushe_cookie"] = cookie
                            cfg["miyoushe_ds_salt"] = salt
                            cfg["miyoushe_uid"] = uid
                            cfg["miyoushe_server"] = sv
                            cfg["miyoushe_working"] = f"{label}/{uid}/{sv}/{salt[:6]}"
                            if typed_uid and typed_uid != uid:
                                cfg["miyoushe_uid_hint"] = f"已按 Cookie 修正 UID：{typed_uid} → {uid}"
                            return data, ""
                        if rc == 1034:
                            return None, "1034 米游社限流：请求过于频繁，请等 5~10 分钟再点「保存并验证」"
                        msg = str(data.get("message") or "")
                        if rc == 5003:
                            msg = "5003 数据未公开/角色不在该区服"
                        note = f"{label}/{uid}/{sv} → {rc} {msg}".strip()
                        if note not in seen:
                            seen.append(note)
                    except Exception as exc:  # noqa: BLE001
                        note = f"{label}/{uid}/{sv} → {type(exc).__name__}"
                        if note not in seen:
                            seen.append(note)
        # 第一个 Cookie 变体已经成功反查到角色时，不再重复试旧键组，减少风控
        if roles and idx == 0 and label != "整串 Cookie":
            break
    return None, "；".join(seen[:4])


class GenshinPoller(threading.Thread):
    def __init__(self, hub, cfg) -> None:
        super().__init__(name="hub-genshin", daemon=True)
        self.hub = hub
        self.cfg = cfg
        self.stop = threading.Event()
        self._warned = False
        self._fail_count = 0
        self._fail = 0
        self._next_retry = 0.0
        # 手动「立即拉取」/ 冷却结束补验证 / 后台轮询可能同时触发，互斥避免请求叠加成突发
        self._lock = threading.Lock()
        # 空闲判定基线：进程刚启动时 GetLastInputInfo 会指向开机时间，
        # 若直接按「距上次输入 >15 分钟」判断，开机/重启后第一次轮询必然被误杀。
        self._started_at = time.time()

    # ---------- 调度 ----------
    def interval(self) -> float:
        mins = float(self.cfg.get("miyoushe_interval_min", 15) or 15)
        base = max(300.0, mins * 60.0)
        jitter_sec = float(self.cfg.get("miyoushe_jitter_sec") or 60)
        jitter = random.uniform(-jitter_sec, jitter_sec)
        return max(120.0, base + jitter)

    def run(self) -> None:
        # 启动后稍等，避免和首屏 UI 抢资源
        self.stop.wait(3.0)
        while not self.stop.is_set():
            try:
                from app import system as sysmod

                idle_ok = (time.time() - self._started_at) > 900
                if idle_ok and sysmod.system_idle_seconds() > 900:
                    self.hub.log("电脑已空闲 15 分钟，暂停米游社拉取（有输入后恢复）", "info")
                    self.stop.wait(300.0)
                    continue
            except Exception:  # noqa: BLE001
                pass
            try:
                self.tick()
            except Exception as exc:  # noqa: BLE001
                self.hub.log(f"米游社拉取异常：{exc}", "warn")
            wait = self.interval()
            # 限流冷却期间不睡满整轮：在冷却结束点附近醒来补一次验证，避免用户干等 15 分钟
            try:
                cd = float(self.cfg.get("miyoushe_cooldown_until") or 0)
            except (TypeError, ValueError):
                cd = 0.0
            if cd > time.time():
                wait = max(30.0, min(wait, cd - time.time() + random.uniform(3.0, 12.0)))
            self.hub.log(
                f"米游社下次拉取：{int(wait // 60)} 分 {int(wait % 60)} 秒后"
                + ("（冷却结束即验证）" if cd > time.time() else ""),
                "info",
            )
            self.stop.wait(wait)

    # ---------- 单次 ----------
    def _set_status(self, error: str | None) -> None:
        with self.hub.lock:
            if error is None:
                self.hub.stats["miyoushe_ok_at"] = int(time.time())
                self.hub.stats["miyoushe_error"] = ""
            else:
                self.hub.stats["miyoushe_error"] = error

    def _fetch(self, cfg) -> dict:
        last_exc: Exception | None = None
        for attempt in range(RETRIES + 1):
            try:
                return fetch_daily_note(cfg)
            except urllib.error.HTTPError as exc:
                last_exc = exc
                if 400 <= exc.code < 500:
                    break
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
            if attempt < RETRIES:
                time.sleep(RETRY_DELAY)
        raise last_exc if last_exc else RuntimeError("unknown error")

    def tick(self) -> None:
        if not self._lock.acquire(blocking=False):
            return  # 上一轮还没结束：合并本次触发，不再叠加请求
        try:
            self._tick_once()
        except Exception as exc:  # noqa: BLE001
            self._set_status(f"拉取异常：{type(exc).__name__}: {exc}")
            self.hub.log(f"米游社拉取异常：{exc}", "warn")
        finally:
            self._lock.release()

    def _note_fail(self, msg: str) -> None:
        self._fail += 1
        delay = min(900.0, 5.0 * (2 ** min(self._fail - 1, 6))) * random.uniform(0.85, 1.2)
        self._next_retry = time.time() + delay
        self._set_status(f"{msg}（{int(delay)}s 后重试）")
        self.hub.log(f"{msg}，{int(delay)}s 后重试", "warn")

    def _notify_expired(self) -> None:
        """Cookie 失效（-100）：本机置灰 + WebSocket 通知手机端重新绑定。"""
        self._set_status("Cookie 已失效：请在「账号」页重新粘贴 Cookie")
        self.hub.log("米游社 Cookie 已失效（-100），已通知手机端重新绑定", "warn")
        self.cfg["miyoushe_expired"] = True
        try:
            from app import config as _cfgmod
            _cfgmod.save(self.cfg)
        except Exception:  # noqa: BLE001
            pass
        hook = getattr(self, "on_expired", None)
        try:
            if callable(hook):
                hook()
            else:
                self.hub.broadcast({"type": "miyoushe_expired", "ts": time.time()})
        except Exception as exc:  # noqa: BLE001
            self.hub.log(f"通知手机端失败：{type(exc).__name__}", "warn")

    def _tick_once(self) -> None:
        cfg = self.cfg
        if time.time() < self._next_retry:
            return
        if not (cfg.get("miyoushe_cookie") or "").strip() or not (cfg.get("miyoushe_uid") or "").strip():
            if not self._warned:
                self.hub.log("米游社未绑定：请在「账号」页填 Cookie 与 UID", "info")
                self._warned = True
            self._set_status("未绑定：请填写米游社 UID（个人主页可见）")
            return
        self._warned = False

        try:
            cooldown = float(cfg.get("miyoushe_cooldown_until") or 0)
            if cooldown > time.time():
                left = int((cooldown - time.time()) / 60) + 1
                self._set_status(f"限流冷却中：约 {left} 分钟后自动重试")
                return
            data, probe_err = probe_daily_note(cfg)
            if data is None:
                if "1034" in (probe_err or ""):
                    hits = int(cfg.get("miyoushe_cooldown_hits") or 0)
                    wait = _cooldown_seconds(cfg, hits)
                    cfg["miyoushe_cooldown_until"] = time.time() + wait
                    cfg["miyoushe_cooldown_hits"] = hits + 1
                    try:
                        from app import config as _cfgmod
                        _cfgmod.save(cfg)
                    except Exception:  # noqa: BLE001
                        pass
                    self.hub.log(
                        f"米游社触发限流（1034），暂停拉取 {wait // 60} 分钟"
                        f"（连续第 {hits + 1} 次；期间星铁便笺一并暂停）",
                        "warn",
                    )
                    self._set_status(f"限流冷却中：约 {wait // 60} 分钟后自动重试")
                    return
                if "-100" in (probe_err or ""):
                    self._notify_expired()
                    return
                self._note_fail(probe_err or "拉取失败")
                return
        except urllib.error.HTTPError as exc:
            self._note_fail(f"网络异常 HTTP {exc.code}")
            return
        except Exception as exc:  # noqa: BLE001
            self._note_fail(f"网络异常：{type(exc).__name__}")
            return

        retcode = data.get("retcode")
        if retcode == -100:
            self._notify_expired()
            return
        if retcode == -1:
            self._set_status("签名校验失败（-1），需更新 salt/app_version")
            self.hub.log("米游社签名校验失败（-1），可在 config.json 更新 miyoushe_salt / miyoushe_app_version", "warn")
            return
        if retcode == 10001:
            msg = "Cookie 无效或已过期（10001 Please login）：重新登录米游社后复制 ltuid_v2 / ltoken_v2"
            self._set_status(msg)
            self.hub.log(msg, "warn")
            return
        if retcode == 1008:
            msg = "用户信息不匹配（1008）：Cookie 与 UID 不是同一账号，或令牌已失效"
            self._set_status(msg)
            self.hub.log(msg, "warn")
            return
        if retcode != 0:
            self._note_fail(f"retcode={retcode} {data.get('message', '')}".strip())
            return

        cfg["miyoushe_expired"] = False
        note = data.get("data") or {}
        try:
            resin = int(note.get("current_resin", 0))
            max_resin = int(note.get("max_resin", 200) or 200)
            done_tasks = int(note.get("finished_task_num", 0))
            total_tasks = int(note.get("total_task_num", 0))
            exp_cur = int(note.get("current_expedition_num", 0))
            exp_total = int(note.get("total_expedition_num", 0))
        except (TypeError, ValueError):
            self._set_status("字段异常，忽略本轮")
            self.hub.log("米游社数据字段异常，忽略本轮", "warn")
            return

        self._fail = 0
        self._next_retry = 0.0
        self._fail_count = 0
        had_cooldown = bool(cfg.get("miyoushe_cooldown_until"))
        if had_cooldown:
            cfg["miyoushe_cooldown_until"] = 0
            cfg["miyoushe_cooldown_hits"] = 0
        if cfg.get("miyoushe_working") or had_cooldown:
            try:
                from app import config as _cfgmod
                _cfgmod.save(cfg)
            except Exception:  # noqa: BLE001
                pass
        with self.hub.lock:
            stats = self.hub.stats
            stats["resin"] = resin
            stats["max_resin"] = max_resin
            stats["tasks"] = f"{done_tasks}/{total_tasks}"
            stats["expedition"] = f"{exp_cur}/{exp_total}"
            stats["miyoushe_updated"] = int(time.time())
            stats["miyoushe_ok_at"] = int(time.time())
            stats["miyoushe_error"] = ""
        self.hub.log(
            f"米游社：树脂 {resin}/{max_resin} · 委托 {done_tasks}/{total_tasks} · 探索 {exp_cur}/{exp_total}",
            "info",
        )
        self.hub.broadcast(
            {
                "type": "status",
                "resin": resin,
                "max_resin": max_resin,
                "tasks": f"{done_tasks}/{total_tasks}",
                "ts": time.time(),
            }
        )


# ---------- 模块描述（供 UI/协议使用） ----------
from app.modules import GameModule, register  # noqa: E402

GAME = "genshin"
MODULE = register(GameModule(
    game=GAME,
    name="原神",
    title="原神控制台",
    accent="#4fc3f7",
))

# 兼容旧名
MiyoushePoller = GenshinPoller
