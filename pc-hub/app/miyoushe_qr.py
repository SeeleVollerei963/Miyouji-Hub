"""米游社网页扫码登录（passport-api.miyoushe.com /web/createQRLogin + queryQRLoginStatus）。

协议参考 UIGF-org/mihoyo-api-collect 与 MHY_Scanner 的公开实现：
  POST /account/ma-cn-passport/web/createQRLogin         -> data.url / data.ticket
  GET  /account/ma-cn-passport/web/queryQRLoginStatus    -> data.status / data.tokens[]
  token_types=4 表示同时索要 cookie_token 与 ltoken（网页通道会下发 v2 版本）。

本模块不持久化任何东西，device_id 由调用方（config）提供并保持不变。
"""
from __future__ import annotations

import json
import time
import uuid
from typing import Any

API = "https://passport-api.miyoushe.com/account/ma-cn-passport"
UA = (
    "Mozilla/5.0 (Linux; Android 13; 22081212C Build/TKQ1.220807.001; wv) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/111.0.5563.116 "
    "Mobile Safari/537.36 miHoYoBBS/2.109.0"
)

TOKEN_NAMES = {1: "stoken", 2: "ltoken", 4: "cookie_token"}


def _headers(device_id: str) -> dict[str, str]:
    return {
        "User-Agent": UA,
        "Accept": "application/json",
        "x-rpc-app_id": "bll8iq97cem8",
        "x-rpc-device_id": device_id,
        "x-rpc-client_type": "5",
        "x-rpc-app_version": "2.109.0",
        "Origin": "https://webstatic.mihoyo.com",
        "Referer": "https://webstatic.mihoyo.com/",
    }


def ensure_device_id(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw or len(raw) < 16:
        return str(uuid.uuid4())
    return raw


def create_qr(device_id: str, http) -> dict[str, Any]:
    r = http.request(
        "POST",
        f"{API}/web/createQRLogin",
        headers=_headers(device_id),
        timeout=15,
    )
    data = r.json()
    if data.get("retcode") != 0:
        raise RuntimeError(f"createQRLogin retcode={data.get('retcode')} {data.get('message')}")
    d = data["data"]
    return {"url": d["url"], "ticket": d["ticket"], "device_id": device_id}


def query_status(device_id: str, ticket: str, http) -> dict[str, Any]:
    r = http.request(
        "POST",
        f"{API}/web/queryQRLoginStatus",
        params={"ticket": ticket, "token_types": 4},
        headers=_headers(device_id),
        timeout=15,
    )
    return r.json()


def extract_cookie(data: dict[str, Any], device_id: str) -> tuple[str | None, str | None, str | None]:
    """把 Confirmed 返回转成 cookie 串。

    返回 (cookie, uid, debug)。
    """
    d = data.get("data") or {}
    info = d.get("user_info") or {}
    aid = str(info.get("aid") or info.get("mid") or (d.get("user_info") or {}).get("account_id") or "")
    tokens = {int(t.get("token_type", 0)): str(t.get("token", "")) for t in (d.get("tokens") or [])}
    debug = json.dumps({k: (v[:10] + "…") for k, v in tokens.items()}, ensure_ascii=False)
    cookie_token = tokens.get(4) or ""
    ltoken = tokens.get(2) or ""
    if not (cookie_token and ltoken and aid):
        return None, None, f"tokens={debug} aid={aid} status={d.get('status')}"
    names = [
        ("cookie_token", cookie_token),
        ("ltoken", ltoken),
        ("cookie_token_v2", cookie_token),
        ("ltoken_v2", ltoken),
        ("ltuid", aid),
        ("ltuid_v2", aid),
        ("account_id", aid),
        ("account_id_v2", aid),
        ("login_ticket", ""),
        ("mid", aid),
    ]
    cookie = "; ".join(f"{k}={v}" for k, v in names if v)
    return cookie, aid, debug


def wait_loop(poll_fn, seconds: float = 1.2) -> None:  # pragma: no cover - 仅用于桥接
    while True:
        time.sleep(seconds)
        yield
