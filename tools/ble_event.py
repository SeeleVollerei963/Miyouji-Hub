# -*- coding: utf-8 -*-
"""通过 BLE 给手表发一条事件，用来验证"通知提醒"。"""

import asyncio
import json

from bleak import BleakClient, BleakScanner

NUS = "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
RX = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"


async def find():
    dev = await BleakScanner.find_device_by_name("Seele-Watch", timeout=6.0)
    if dev:
        return dev
    found = await BleakScanner.discover(timeout=8.0, return_adv=True)
    for _addr, (d, adv) in found.items():
        if NUS in " ".join(adv.service_uuids).lower():
            return d
    return None


async def main():
    dev = await find()
    if not dev:
        print("[ble] 没找到手表")
        return
    async with BleakClient(dev) as c:
        await c.connect()
        msg = {"t": "event", "kind": "resin", "text": "树脂已满 180/180"}
        await c.write_gatt_char(RX, json.dumps(msg, ensure_ascii=False).encode(), response=False)
        print("[ble] 已发送事件", msg["text"])
        await asyncio.sleep(0.6)


asyncio.run(main())
