# -*- coding: utf-8 -*-
"""修掉 main.cpp 里两处 GBK 事故遗留的乱码日志。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

fixes = [
    ('[boot] AXP2101 鏈搷搴旓紝缁х画鐢?USB 渚涚數鍚姩',
     '[boot] AXP2101 无响应，继续用 USB 供电启动'),
    ('[boot] 鑷 pmu=%d tp=%d rtc=%d imu=%d sd=%d',
     '[boot] 自检 pmu=%d tp=%d rtc=%d imu=%d sd=%d'),
]
for a, b in fixes:
    if a in s:
        s = s.replace(a, b)
        print("fixed:", b)
    else:
        print("skip (not found):", a[:20])

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
