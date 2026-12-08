# -*- coding: utf-8 -*-
import time, serial
sp = serial.Serial('COM3', 115200, timeout=0.3)
t0 = time.time()
with open(r"docs\tp-live.log", "w", encoding="utf-8") as f:
    while time.time() - t0 < 120:
        ln = sp.readline()
        if not ln:
            continue
        t = ln.decode("utf-8", "replace").rstrip()
        if any(k in t for k in ("[tp]", "[swipe]", "[tap]", "INT", "[ui]")):
            f.write("%6.1f %s\n" % (time.time() - t0, t[:110]))
            f.flush()
sp.close()
print("done")
