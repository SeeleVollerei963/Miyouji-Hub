"""米游社 Cookie 解析/组装（纯函数，不依赖 Qt）。"""
from __future__ import annotations

KNOWN = ("ltuid", "ltoken", "cookie_token", "ltmid", "account_id")


def parse_cookie(raw: str) -> dict[str, str]:
    """把整串 Cookie 拆成 ltuid/ltoken/cookie_token/ltmid；v2 键名优先。"""
    found: dict[str, str] = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        key, value = part.split("=", 1)
        key, value = key.strip(), value.strip()
        base = key[:-3] if key.endswith("_v2") else key
        if base in KNOWN and value:
            if key.endswith("_v2"):
                found[base] = value
            else:
                found.setdefault(base, value)
    return found


def split_cookie(raw: str) -> tuple[dict[str, str], str]:
    """返回 (已知字段, 其余原样串)。"""
    found: dict[str, str] = {}
    extra: list[str] = []
    for part in (raw or "").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        key, value = part.split("=", 1)
        key, value = key.strip(), value.strip()
        base = key[:-3] if key.endswith("_v2") else key
        if base in KNOWN and value:
            if key.endswith("_v2"):
                found[base] = value
            else:
                found.setdefault(base, value)
        else:
            extra.append(part)
    return found, "; ".join(extra)
