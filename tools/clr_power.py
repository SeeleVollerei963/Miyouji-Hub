# -*- coding: utf-8 -*-
import time, serial
sp = serial.Serial('COM3', 115200, timeout=0.3, write_timeout=3)
time.sleep(0.4); sp.reset_input_buffer()
sp.write(b'pc\n'); time.sleep(1.0)
sp.write(b'pr 3\n'); time.sleep(1.2)
t0 = time.time(); out = []
while time.time() - t0 < 2:
    ln = sp.readline()
    if ln:
        out.append(ln.decode('utf-8', 'replace').rstrip()[:90])
sp.close()
print('\n'.join(out[:6]))
