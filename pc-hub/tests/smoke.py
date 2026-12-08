"""端到端冒烟测试：起 headless 中枢 → Webhook 去重/队列 → WS 补发/实时 → UDP 广播。"""
from __future__ import annotations

import json
import os
import queue
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HUB = Path(__file__).resolve().parent.parent
WEB_PORT = 18088
UDP_PORT = 18000
sys.path.insert(0, str(HUB / "vendor"))

from websockets.asyncio.client import connect  # noqa: E402
import asyncio  # noqa: E402

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + ((" | " + detail) if detail else ""))


def http_json(method: str, path: str, body: dict | None = None) -> dict:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(f"http://127.0.0.1:{WEB_PORT}{path}", data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read())


def udp_listener(out: "queue.Queue[bytes]") -> None:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("", UDP_PORT))
        s.settimeout(12)
        out.put(s.recvfrom(2048)[0])
    except Exception as exc:
        out.put(b"__ERR__" + str(exc).encode())
    finally:
        s.close()


async def ws_flow(ws_port: int, token: str) -> None:
    url = f"ws://127.0.0.1:{ws_port}/?token={token}&device=smoke-phone"
    async with connect(url, open_timeout=8) as ws:
        hello = json.loads(await asyncio.wait_for(ws.recv(), 5))
        check("WS hello", hello.get("type") == "hello" and hello.get("hub") == "米游姬", json.dumps(hello, ensure_ascii=False))

        got = []
        for _ in range(10):
            msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
            if msg.get("type") == "event":
                got.append(msg["event"])
        check("离线队列补发 10 条", len(got) == 10, f"got={len(got)}")

        status = json.loads(await asyncio.wait_for(ws.recv(), 5))
        check("WS status 快照", status.get("type") == "status", str(status.get("status", {}).get("recv")))

        await ws.send(json.dumps({"type": "phone_status", "phone": {"battery": 88, "resin": 120}}))

        # 实时事件：无客户端时不应入队，有客户端时应立即推送
        http_json("POST", "/bettergi", {"type": "resin", "title": "树脂", "message": "实时测试"})
        msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
        check("实时转发", msg.get("type") == "event" and msg["event"]["title"] == "树脂",
              json.dumps(msg, ensure_ascii=False))


def main() -> int:
    cfg_path = HUB / "config.json"
    proc = subprocess.Popen(
        [sys.executable, "-X", "utf8", "main.py", "--headless", "--webhook-port", str(WEB_PORT), "--udp-port", str(UDP_PORT)],
        cwd=str(HUB), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"),
    )
    lines: "queue.Queue[str]" = queue.Queue()

    def reader() -> None:
        for line in proc.stdout:
            lines.put(line.rstrip())
            try:
                print("  hub>", line.rstrip(), flush=True)
            except Exception:
                pass

    threading.Thread(target=reader, daemon=True).start()

    udp_q: "queue.Queue[bytes]" = queue.Queue()
    threading.Thread(target=udp_listener, args=(udp_q,), daemon=True).start()

    ws_port = None
    deadline = time.time() + 25
    while time.time() < deadline:
        try:
            line = lines.get(timeout=0.5)
        except queue.Empty:
            continue
        if "READY" in line:
            ws_port = int(line.split("ws=")[1].split()[0])
            break
    check("中枢启动就绪", ws_port is not None, f"ws_port={ws_port}")
    if ws_port is None:
        proc.terminate()
        return 1

    token = json.loads(cfg_path.read_text("utf-8"))["token"]

    try:
        pkt = udp_q.get(timeout=12)
        text = pkt.decode("utf-8", "replace")
        parts = text.split(":")
        ok = text.startswith("MIYOUJI_HUB:") and len(parts) == 4 and parts[2] == str(ws_port) and parts[3] == token
        check("UDP 广播格式", ok, text)
    except queue.Empty:
        check("UDP 广播格式", False, "12s 内未收到广播包")

    webhook_url = "http://127.0.0.1:18088/bettergi"  # noqa: F841
    # 1) 去重：同内容连发两次
    r1 = http_json("POST", "/bettergi", {"type": "bgi", "title": "测试", "message": "同一条"})
    r2 = http_json("POST", "/bettergi", {"type": "bgi", "title": "测试", "message": "同一条"})
    check("同内容去重", r1.get("duplicate") is False and r2.get("duplicate") is True, json.dumps([r1, r2], ensure_ascii=False))

    # 2) 队列上限 10
    for i in range(12):
        http_json("POST", "/bettergi", {"type": "bgi", "title": f"事件{i}", "message": f"msg-{i}"})
    health = http_json("GET", "/health")
    check("离线队列封顶 10", health["queue"] == 10, f"queue={health['queue']} recv={health['recv']} dup={health['dup']}")

    # 3) WS 补发 + 实时 + 手机状态
    asyncio.run(ws_flow(ws_port, token))

    # 4) 手机状态已同步
    health = http_json("GET", "/health")
    phone = health.get("phone") or {}
    check("手机状态同步", phone.get("battery") == 88 and health.get("resin") == 120, json.dumps(health.get("phone"), ensure_ascii=False))

    check("Webhook 健康检查", health.get("ok") is True and health.get("fatal") is None, json.dumps(health, ensure_ascii=False))
    proc.terminate()
    try:
        proc.wait(5)
    except subprocess.TimeoutExpired:
        proc.kill()

    failed = [n for n, ok, _ in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} passed")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
