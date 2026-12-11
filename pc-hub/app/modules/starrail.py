"""星穹铁道便笺：复用米游社 Cookie，game_biz=hkrpg_cn。

- 角色查询：binding/api/getUserGameRolesByCookie?game_biz=hkrpg_cn
- 便笺：/game_record/app/hkrpg/api/note（失败时回退 index）
- 字段按「有就用」解析，米游社改字段名时不至于整页崩掉。
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

from app.modules.genshin import _cookie_variants, _headers, _make_ds, fetch_roles as _fetch_roles_genshin

ROLES_URL = "https://api-takumi.mihoyo.com/binding/api/getUserGameRolesByCookie?game_biz=hkrpg_cn"
NOTE_URL = "https://api-takumi-record.mihoyo.com/game_record/app/hkrpg/api/note"
INDEX_URL = "https://api-takumi-record.mihoyo.com/game_record/app/hsr/api/index"


def fetch_roles(cfg, cookie: str, timeout: float = 6.0) -> list[dict]:
    headers = _headers(cfg)
    headers["Cookie"] = cookie
    headers["DS"] = _make_ds("", "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs")
    req = urllib.request.Request(ROLES_URL, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if int(data.get("retcode", -1)) != 0:
        raise RuntimeError(f"retcode={data.get('retcode')} {data.get('message')}")
    out = []
    for item in ((data.get("data") or {}).get("list") or []):
        if str(item.get("game_biz", "")).startswith("hkrpg"):
            out.append({
                "uid": str(item.get("game_uid") or "").strip(),
                "region": str(item.get("region") or "prod_gf_cn").strip(),
                "nickname": str(item.get("nickname") or "").strip(),
            })
    return out


def _get_json(cfg, cookie: str, url: str, query: str, timeout: float = 8.0) -> dict:
    headers = _headers(cfg)
    headers["Cookie"] = cookie
    headers["DS"] = _make_ds(query, "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs")
    req = urllib.request.Request(f"{url}?{query}", headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _pick(data: dict, *names, default=0):
    for n in names:
        if n in data and data[n] is not None:
            return data[n]
    return default


def fetch_starrail(cfg, timeout: float = 8.0) -> dict:
    variants = _cookie_variants(cfg)
    if not variants:
        return {"error": "未填写 Cookie（账号绑定页）"}
    uid = (cfg.get("starrail_uid") or "").strip()
    server = (cfg.get("starrail_server") or "").strip()
    last_err = ""
    for label, cookie in variants[:2]:
        roles = []
        if not uid or not server:
            try:
                roles = fetch_roles(cfg, cookie, timeout=timeout)
                if roles:
                    uid, server = roles[0]["uid"], roles[0]["region"]
                    cfg["starrail_uid"] = uid
                    cfg["starrail_server"] = server
                    cfg["starrail_nickname"] = roles[0]["nickname"]
            except Exception as exc:  # noqa: BLE001
                last_err = f"{label} 角色查询：{exc}"
        if not uid:
            continue
        servers = [server] if server else ["prod_gf_cn", "prod_qd_cn"]
        for sv in servers:
            q = f"role_id={uid}&server={sv}"
            for url in (NOTE_URL,):
                try:
                    data = _get_json(cfg, cookie, url, q, timeout=timeout)
                except Exception as exc:  # noqa: BLE001
                    last_err = f"{label} {url.rsplit('/', 2)[-2]}/{url.rsplit('/', 1)[-1]}：{exc}"
                    continue
                if int(data.get("retcode", -1)) != 0:
                    rc = int(data.get("retcode"))
                    if rc == 10035:
                        last_err = "米游社拒绝（10035：风控/限流，稍后重试）"
                    elif rc == -10001:
                        last_err = "请求被拒（-10001：参数/签名不符）"
                    else:
                        last_err = f"retcode={rc} {data.get('message')}"
                    continue
                d = data.get("data") or {}
                return {
                    "uid": uid,
                    "server": sv,
                    "nickname": cfg.get("starrail_nickname") or "",
                    "power": int(_pick(d, "current_stamina", "current_resin", default=0) or 0),
                    "power_max": int(_pick(d, "max_stamina", "max_resin", default=240) or 240),
                    "recover_sec": int(_pick(d, "stamina_recover_time", "resin_recover_time", default=0) or 0),
                    "daily_done": int(_pick(d, "daily_activity", "daily_task_num", default=0) or 0),
                    "daily_total": int(_pick(d, "daily_activity_max", default=500) or 500),
                    "su_score": int(_pick(d, "rogue_score", "simulated_universe_score", default=0) or 0),
                    "su_max": int(_pick(d, "rogue_score_max", default=14000) or 14000),
                    "echoes_left": int(_pick(d, "echo_num", "weekly_echo_num", default=0) or 0),
                    "dispatch_done": int(_pick(d, "accepted_epedition_num", default=0) or 0),
                    "dispatch_total": int(_pick(d, "total_expedition_num", default=0) or 0),
                    "source": url.rsplit("/", 1)[-1],
                }
    return {"error": last_err or "未获取到星铁便笺（请确认 UID/区服）"}


class StarRailPoller:
    """后台 12 分钟拉一次星铁便笺（带抖动），无 UID 时静默。"""

    def __init__(self, hub, cfg) -> None:
        import threading

        self.hub = hub
        self.cfg = cfg
        self._stop = threading.Event()
        self._thread = None
        self._paused = False

    def start(self) -> None:
        import random
        import threading
        import time

        def loop() -> None:
            while not self._stop.is_set():
                try:
                    # 米游社限流冷却期间完全跳过星铁请求：账号/IP 的风控是共用的，
                    # 此时再打接口只会拿到 10035 并延长冷却。
                    try:
                        cd = float(self.cfg.get("miyoushe_cooldown_until") or 0)
                    except (TypeError, ValueError):
                        cd = 0.0
                    if cd > time.time():
                        if not self._paused:
                            self._paused = True
                            self.hub.log(
                                "星铁便笺：米游社限流冷却中，暂停拉取（冷却结束后自动恢复）", "info"
                            )
                        self._stop.wait(60)
                        continue
                    if self._paused:
                        self._paused = False
                        self.hub.log("星铁便笺：冷却结束，恢复拉取", "info")
                    if (self.cfg.get("miyoushe_cookie") or "").strip():
                        data = fetch_starrail(self.cfg)
                        if data.get("error"):
                            self.hub.log(f"星铁便笺：{data['error']}", "warn")
                        else:
                            self.hub.set_starrail(data)
                            self.hub.log(f"星铁便笺：开拓力 {data.get('power')}/{data.get('power_max')}", "info")
                except Exception as exc:  # noqa: BLE001
                    self.hub.log(f"星铁便笺异常：{exc!r}", "error")
                self._stop.wait(12 * 60 + random.randint(-60, 60))

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
