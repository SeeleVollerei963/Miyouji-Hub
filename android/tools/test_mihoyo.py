import hashlib
import os
import random
import time
import urllib.request
from urllib.parse import urlencode

cookie = os.environ.get("MIHOYO_COOKIE", "")
uid = os.environ.get("MIHOYO_UID", "")
server = os.environ.get("MIHOYO_SERVER", "cn_gf01")
if server == "天空岛":
    server = "cn_gf01"
elif server == "世界树":
    server = "cn_qd01"

for salt in [
    "xV8v4Qu54lUKrEYFZkJhB8cuOh9Asafs",
    "6s25p5ox5y14umn1p61aqyyvbvvl3lrt",
    "d9200c846b10886e8c874fc33c8f308b",
]:
    t = int(time.time())
    r = random.randint(100001, 200000)
    query = urlencode({"role_id": uid, "server": server})
    q = "&".join(sorted(query.split("&")))
    ds = f"{t},{r}," + hashlib.md5(f"salt={salt}&t={t}&r={r}&b=&q={q}".encode()).hexdigest()
    url = "https://api-takumi-record.mihoyo.com/game_record/app/genshin/api/dailyNote?" + query
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": cookie,
            "DS": ds,
            "User-Agent": "Mozilla/5.0 (Linux; Android 12; M2101K9C Build/TKQ1.220829.002; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/108.0.5359.128 Mobile Safari/537.36 miHoYoBBS/2.11.1",
            "Referer": "https://webstatic.mihoyo.com",
            "Origin": "https://webstatic.mihoyo.com",
            "X-Requested-With": "com.mihoyo.hyperion",
            "x-rpc-app_version": "2.11.1",
            "x-rpc-client_type": "5",
            "x-rpc-language": "zh-cn",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", "replace")
        print("salt", salt[:6], "http", resp.status, body[:300])
    except Exception as e:
        print("salt", salt[:6], "error", repr(e))
