# -*- coding: utf-8 -*-
"""给手表配网（SSID 带空格，用引号参数）。"""
import time

import serial

SSID = "YANG 0410"
PWD = "6D4g9^69"

sp = serial.Serial("COM3", 921600, timeout=0.1)
time.sleep(0.6)
sp.reset_input_buffer()
sp.write(('n "%s" %s\n' % (SSID, PWD)).encode())
time.sleep(9)
sp.write(b"i\n")
time.sleep(1.5)
t0 = time.time()
keep = []
while time.time() - t0 < 6:
    ln = sp.readline()
    if not ln:
        continue
    t = ln.decode("utf-8", "replace").rstrip()
    if "[wifi]" in t or "[info]" in t:
        keep.append(t)
sp.close()
print("\n".join(keep[-8:]))
