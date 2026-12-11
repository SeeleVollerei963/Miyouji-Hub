"""天气源：以 MSN（微软天气）为准，供「中枢下发、手机直接显示」使用。

手机不再自己取天气，避免两端数字不一致；中枢每 10 分钟取一次，连上就推一次。
"""
from __future__ import annotations

import json
import re
import threading
import time
import urllib.parse
import urllib.request

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
_URL = "https://www.msn.com/zh-cn/weather/forecast/in-{q}"
_LOCK = threading.Lock()
_CACHE: dict = {"at": 0.0, "data": None}
_TTL = 600.0


def _get(url: str, timeout: float = 12.0) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept-Language": "zh-CN,zh;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
        return raw.decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return None


def fetch(city: str = "天水市", force: bool = False) -> dict | None:
    """返回 {place, condition, temp, source, ts}；失败返回 None（不抛）。"""
    now = time.time()
    with _LOCK:
        if not force and _CACHE["data"] and now - _CACHE["at"] < _TTL:
            return dict(_CACHE["data"])
    url = _URL.format(q=urllib.parse.quote(city))
    html = _get(url)
    if not html:
        return None
    m_temp = re.search(r'"currentTemperature":"(-?[0-9.]+)"', html)
    if not m_temp:
        return None
    m_cond = re.search(r'"shortCap":"([^"]{1,12})"', html)
    m_sky = re.search(r'"skycode":\{"children":"([^"]{1,12})"\}', html)
    cond = (m_cond.group(1) if m_cond else (m_sky.group(1) if m_sky else "未知")).strip()
    try:
        temp = int(round(float(m_temp.group(1))))
    except Exception:  # noqa: BLE001
        return None
    data = {"place": city, "condition": cond, "temp": temp, "source": "msn", "ts": now}
    with _LOCK:
        _CACHE["at"], _CACHE["data"] = now, dict(data)
    return data


if __name__ == "__main__":
    print(json.dumps(fetch(force=True), ensure_ascii=False))