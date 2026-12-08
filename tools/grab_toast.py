# -*- coding: utf-8 -*-
"""抓一帧悬浮窗：发 t 立刻抓，看 toast 位置与遮挡。"""
import sys
import time

import numpy as np
import serial
from PIL import Image

W, H = 410, 502
NEED = W * H * 2
HEADER = b"[fbraw] 410 502"
END = b"[fbraw] end"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages\toast.png"

sp = serial.Serial("COM3", 921600, timeout=0.2)
time.sleep(1.0)
sp.reset_input_buffer()
sp.write(b"h\n")
time.sleep(0.8)
sp.write(b"t\n")
time.sleep(0.25)
sp.write(b"G\n")

buf = bytearray()
t0 = time.time()
while time.time() - t0 < 30:
    chunk = sp.read(65536)
    if chunk:
        buf += chunk
        k = buf.rfind(END)
        if k > 0 and k - buf.find(HEADER) >= NEED:
            break
sp.close()

raw = bytes(buf)
i = raw.find(HEADER)
k = raw.rfind(END)
body = raw[i + len(HEADER):k].lstrip(b"\r\n")[:NEED]
a = np.frombuffer(body, dtype="<u2").reshape(H, W)
img = np.stack([((a >> 11) & 0x1F) << 3, ((a >> 5) & 0x3F) << 2, (a & 0x1F) << 3], -1).astype(np.uint8)
Image.fromarray(img).save(OUT)
print("saved", OUT, len(body))
