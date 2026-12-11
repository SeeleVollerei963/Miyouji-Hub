#!/usr/bin/env python3
"""24h 挂测采样器：每 60s 打一次 /health，写 CSV 并统计桥在线率。

用法：
    python soak/sampler.py --hours 24 --port 8088
输出：
    soak/live-<YYYYmmdd-HHMM>.csv   ts, clients, queue, ws_latency_ms, ok
    stdout 每分钟一行，结束时打印在线率汇总
"""
import argparse
import csv
import datetime as dt
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def once(port: int, timeout: float = 5.0):
    url = f"http://127.0.0.1:{port}/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8"))
        return True, data
    except Exception as e:  # noqa: BLE001
        return False, {"error": str(e)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--port", type=int, default=8088)
    ap.add_argument("--interval", type=float, default=60)
    args = ap.parse_args()

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    os.makedirs(HERE, exist_ok=True)
    path = os.path.join(HERE, f"live-{stamp}.csv")
    end = time.time() + args.hours * 3600
    total = 0
    online = 0
    down_since = None
    longest_down = 0.0

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ts", "clients", "queue", "ws_latency_ms", "ok"])
        while time.time() < end:
            ok, data = once(args.port)
            total += 1
            clients = int(data.get("clients") or 0) if ok else 0
            queue = data.get("queue") if ok else -1
            lat = (data.get("ws") or {}).get("latency_ms") if ok else None
            w.writerow([
                dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                clients, queue, lat, 1 if ok else 0,
            ])
            f.flush()
            if clients > 0:
                online += 1
                if down_since is not None:
                    longest_down = max(longest_down, time.time() - down_since)
                    down_since = None
            elif down_since is None:
                down_since = time.time()
            print(f"[{dt.datetime.now():%H:%M:%S}] ok={int(ok)} clients={clients} queue={queue}", flush=True)
            time.sleep(args.interval)

    if down_since is not None:
        longest_down = max(longest_down, time.time() - down_since)
    rate = (online / total * 100.0) if total else 0.0
    print(f"SOAK_DONE samples={total} online_rate={rate:.2f}% longest_down={longest_down:.0f}s csv={path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())