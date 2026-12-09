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


def query_status(device_id: str, ticket: str, http) -> tuple[dict[str, Any], list[str]]:
    r = http.request(
        "POST",
        f"{API}/web/queryQRLoginStatus",
        params={"ticket": ticket, "token_types": 4},
        headers=_headers(device_id),
        timeout=15,
    )
    cookies: list[str] = []
    try:
        raw = getattr(r, "raw", None)
        if raw is not None and hasattr(raw, "headers") and hasattr(raw.headers, "getlist"):
            cookies = raw.headers.getlist("Set-Cookie")
    except Exception:  # noqa: BLE001
        cookies = []
    if not cookies:
        sc = r.headers.get("Set-Cookie") if hasattr(r, "headers") else ""
        if sc:
            cookies = [sc]
    return r.json(), cookies


def _cookie_pairs(set_cookies: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in set_cookies:
        first = (line or "").split(";", 1)[0]
        if "=" in first:
            k, v = first.split("=", 1)
            k = k.strip()
            v = v.strip()
            if k and v:
                out[k] = v
    return out


def extract_cookie(
    data: dict[str, Any], device_id: str, set_cookies: list[str] | None = None
) -> tuple[str | None, str | None, str | None]:
    """把 Confirmed 返回转成 cookie 串。

    网页通道的 tokens[] 恒为空（mihoyo-api-collect 明确注明），真正的凭据在
    Confirmed 响应的 Set-Cookie 里：ltoken_v2 / ltuid_v2 / cookie_token_v2 / ltmid_v2。
    返回 (cookie, uid, debug)。
    """
    d = data.get("data") or {}
    info = d.get("user_info") or {}
    jar = _cookie_pairs(set_cookies or [])
    aid = str(
        jar.get("ltuid_v2")
        or jar.get("ltuid")
        or jar.get("account_id_v2")
        or jar.get("account_id")
        or info.get("aid")
        or info.get("mid")
        or ""
    )
    tokens = {int(t.get("token_type", 0)): str(t.get("token", "")) for t in (d.get("tokens") or [])}
    cookie_token = jar.get("cookie_token_v2") or jar.get("cookie_token") or tokens.get(4) or ""
    ltoken = jar.get("ltoken_v2") or jar.get("ltoken") or tokens.get(2) or ""
    ltmid = jar.get("ltmid_v2") or jar.get("ltmid") or jar.get("account_mid_v2") or ""
    debug = json.dumps(
        {
            "tokens": list(tokens.keys()),
            "setcookie": sorted(jar.keys()),
            "aid": aid,
            "status": d.get("status"),
        },
        ensure_ascii=False,
    )
    if not (cookie_token and ltoken and aid):
        return None, None, debug
    names = [
        ("cookie_token_v2", cookie_token),
        ("ltoken_v2", ltoken),
        ("ltuid_v2", aid),
        ("account_id_v2", aid),
        ("ltmid_v2", ltmid),
        ("cookie_token", cookie_token),
        ("ltoken", ltoken),
        ("ltuid", aid),
        ("account_id", aid),
        ("account_mid", ltmid),
    ]
    cookie = "; ".join(f"{k}={v}" for k, v in names if v)
    return cookie, aid, debug


def wait_loop(poll_fn, seconds: float = 1.2) -> None:  # pragma: no cover - 仅用于桥接
    while True:
        time.sleep(seconds)
        yield
