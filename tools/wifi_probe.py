# -*- coding: utf-8 -*-
"""探测 WiFi 状态；必要时用串口 n 命令重新配网。"""
import time

import serial

sp = serial.Serial("COM3", 115200, timeout=0.3)
time.sleep(0.4)
sp.reset_input_buffer()
sp.write(b"i\n")
time.sleep(1.2)

out = []
t0 = time.time()
while time.time() - t0 < 2.0:
    ln = sp.readline()
    if not ln:
        continue
    t = ln.decode("utf-8", "replace").rstrip()
    if "wifi" in t:
        out.append(t[:120])

sp.write('n "YANG 0410" "6D4g9^69"\n'.encode("utf-8"))
t0 = time.time()
while time.time() - t0 < 25:
    ln = sp.readline()
    if not ln:
        continue
    t = ln.decode("utf-8", "replace").rstrip()
    if "[wifi]" in t:
        out.append(t[:100])
sp.close()
print("\n".join(out[-8:]))
