# -*- coding: utf-8 -*-
"""PC 端 BLE 客户端：连 Seele-Watch 的 NUS，下发时间/状态，收手表上报。"""
import asyncio
import json
import sys
import time

from bleak import BleakClient, BleakScanner

NAME = "Seele-Watch"
NUS = "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
RX = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"  # 手机 → 手表（write）
TX = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"  # 手表 → 手表（notify）

KNOWN_MAC = "44:BD:8D:78:77:11"
USE_ADDR = "--addr" in sys.argv


class _ByAddr:
    name = NAME

    def __init__(self, addr):
        self.address = addr


async def find():
    if USE_ADDR:
        print("[ble] 直连 MAC:", KNOWN_MAC)
        return _ByAddr(KNOWN_MAC)
    dev = await BleakScanner.find_device_by_name(NAME, timeout=8.0)
    if dev:
        return dev
    # 固件广播包里只有 NUS 服务 UUID，没有名字：按 UUID 兜底
    print("[ble] 按名字没找到，改按 NUS 服务 UUID 扫描")
    found = await BleakScanner.discover(timeout=10.0, return_adv=True)
    for _addr, (d, adv) in found.items():
        if NUS in " ".join(adv.service_uuids).lower():
            return d
    return None


async def main(dur: float, tts: str = "") -> None:
    print("[ble] 扫描…")
    dev = await find()
    if not dev:
        print("[ble] 没找到 Seele-Watch")
        return
    print(f"[ble] 找到 {dev.address}")

    got = []

    def on_tx(_h, data: bytearray) -> None:
        txt = data.decode("utf-8", "replace")
        got.append(txt)
        print("[rx]", txt)

    async with BleakClient(dev.address, timeout=20.0) as cli:
        print("[ble] 已连接, mtu=", cli.mtu_size)
        await cli.start_notify(TX, on_tx)

        await cli.write_gatt_char(RX, b'{"t":"ping"}\n', response=False)
        now = int(time.time())
        msgs = [
            {"t": "time", "ts": now, "tz": 8},
            {
                "t": "status",
                "battery": 87,
                "charging": False,
                "resin": 118,
                "max": 200,
                "daily": [4, 4],
                "skin": "yusheng",
                "net": "both",
            },
            {"t": "event", "kind": "resin_full", "text": "树脂已满"},
        ]
        for m in msgs:
            await cli.write_gatt_char(RX, (json.dumps(m) + "\n").encode(), response=False)
            await asyncio.sleep(0.25)
        print(f"[ble] 已下发 ping/time/status/event，监听 {dur:.0f}s…")

        t0 = time.time()
        while time.time() - t0 < dur:
            await asyncio.sleep(0.5)
        try:
            await cli.stop_notify(TX)
        except Exception as exc:  # 设备已经断开时不用报错
            print("[ble] stop_notify 跳过:", exc)

    print(f"[ble] 收到 {len(got)} 条通知")
    open(
        r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\ble-test.log",
        "w",
        encoding="utf-8",
    ).write("\n".join(got))


if __name__ == "__main__":
    plain = [a for a in sys.argv[1:] if not a.startswith("--")]
    secs = float(plain[0]) if plain else 10.0
    asyncio.run(main(secs))
