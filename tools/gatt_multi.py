# -*- coding: utf-8 -*-
"""同时建立两路 BLE 连接，验证多连接可用（手机 + PC 并行）。"""
import asyncio

from bleak import BleakClient

MAC = "44:BD:8D:78:77:11"


async def main():
    c1 = BleakClient(MAC, timeout=20)
    await c1.connect()
    print("conn1:", c1.is_connected, "mtu", getattr(c1, "mtu_size", "?"))
    try:
        c2 = BleakClient(MAC, timeout=20)
        await c2.connect()
        print("conn2:", c2.is_connected, "mtu", getattr(c2, "mtu_size", "?"))
        await c2.disconnect()
    except Exception as e:
        print("conn2 failed:", repr(e))
    await c1.disconnect()


asyncio.run(main())
