# -*- coding: utf-8 -*-
"""枚举手表的 GATT 服务/特征，并尝试订阅 notify（与手机 App 的做法一致）。"""
import asyncio

from bleak import BleakClient

MAC = "44:BD:8D:78:77:11"


async def main():
    async with BleakClient(MAC, timeout=20) as c:
        print("connected:", c.is_connected, "mtu:", getattr(c, "mtu_size", "?"))
        for s in c.services:
            print("service", s.uuid)
            for ch in s.characteristics:
                print("   char", ch.uuid, "props:", ",".join(ch.properties))
        tx = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
        got = []

        def cb(_h, data):
            got.append(bytes(data))

        try:
            await c.start_notify(tx, cb)
            print("notify 订阅成功")
            await asyncio.sleep(2.0)
        except Exception as e:
            print("notify 订阅失败:", repr(e))
        print("收到通知:", len(got), [g[:40] for g in got])


asyncio.run(main())
