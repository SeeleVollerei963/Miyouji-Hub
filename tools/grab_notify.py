# -*- coding: utf-8 -*-
import time, serial
import numpy as np
from PIL import Image

sp = serial.Serial("COM3", 921600, timeout=0.2)
time.sleep(2.4)
sp.reset_input_buffer()
sp.write(b"h\n"); time.sleep(0.6)
sp.write("ev 树脂已满 180/180\n".encode("utf-8")); time.sleep(0.2)
sp.write(b"G\n")
W, H = 410, 502; NEED = W * H * 2
HEAD = b"[fbraw] 410 502"; END = b"[fbraw] end"
b = bytearray(); t0 = time.time()
while time.time() - t0 < 20:
    c = sp.read(65536)
    if not c: continue
    b += c
    k = b.rfind(END)
    if k > 0 and k - b.find(HEAD) >= NEED: break
sp.close()
r = bytes(b); i = r.find(HEAD); k = r.rfind(END)
body = r[i+len(HEAD):k].lstrip(b"\r\n")[:NEED]
a = np.frombuffer(body, dtype="<u2").reshape(H, W)
img = np.stack([((a>>11)&0x1F)<<3, ((a>>5)&0x3F)<<2, (a&0x1F)<<3], -1).astype(np.uint8)
Image.fromarray(img).save(r"docs/v2/pages/notify.png")
print("ok")
