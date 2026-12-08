# -*- coding: utf-8 -*-
"""向 P0 桥发送一条模拟 BetterGI 事件。"""
import argparse
import base64
import json
import urllib.parse
import urllib.request
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8088")
    ap.add_argument("--token", default="seele-p0")
    ap.add_argument("--event", default="dragon.end")
    ap.add_argument("--message", default="一条龙完成（命令行模拟）")
    ap.add_argument("--screenshot", default="", help="可选图片路径，会转 base64 一起发送")
    args = ap.parse_args()

    payload = {
        "event": args.event,
        "result": "Success",
        "message": args.message,
        "timestamp": "2026-11-17 21:48:00",
        "send_to": "seele-p0",
    }
    if args.screenshot:
        p = Path(args.screenshot)
        if not p.exists():
            print("screenshot not found:", p)
            return 1
        payload["screenshot"] = base64.b64encode(p.read_bytes()).decode("ascii")

    url = args.url.rstrip("/") + "/mock?token=" + urllib.parse.quote(args.token)
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read().decode("utf-8", "replace")
            print(body)
            return 0 if r.status == 200 else 1
    except Exception as e:
        print("send failed:", e)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
