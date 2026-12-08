# -*- coding: utf-8 -*-
"""抓 WiFi 关联诊断日志。"""
import time

import serial

sp = serial.Serial("COM3", 115200, timeout=0.2)
time.sleep(0.6)
sp.reset_input_buffer()
sp.write('n "YANG 0410" 6D4g9^69\n'.encode())
t0 = time.time()
keep = []
while time.time() - t0 < 18:
    ln = sp.readline()
    if not ln:
        continue
    t = ln.decode("utf-8", "replace").rstrip()
    low = t.lower()
    if any(k in low for k in ("wifi", "auth", "reason", "ssid", "dhcp", "sta")):
        keep.append(t[:160])
sp.close()
print("\n".join(keep[-18:]))
