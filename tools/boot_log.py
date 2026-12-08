# -*- coding: utf-8 -*-
"""看开机 12 秒日志：BLE 广播、WiFi 状态、自检汇总。"""
import time

import serial

sp = serial.Serial("COM3", 115200, timeout=0.3)
time.sleep(0.2)
sp.reset_input_buffer()
lines = []
t0 = time.time()
while time.time() - t0 < 16:
    try:
        ln = sp.readline()
    except Exception:
        continue
    if not ln:
        continue
    try:
        txt = ln.decode("utf-8", "replace").rstrip()
    except Exception:
        continue
    if txt:
        lines.append(txt)
sp.close()

out = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\boot-net.log"
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines[-40:]))
print("--- lines:", len(lines))
