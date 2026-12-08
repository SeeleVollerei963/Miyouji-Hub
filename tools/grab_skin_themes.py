# -*- coding: utf-8 -*-
"""依次切 4 套皮肤，抓表盘帧，拼成 2x2 对比图。"""
import time

import numpy as np
import serial
from PIL import Image, ImageDraw, ImageFont

W, H = 410, 502
NEED = W * H * 2
HEADER = b"[fbraw] 410 502"
END = b"[fbraw] end"
OUTDIR = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages"
NAMES = ["愈生佑翎", "彼岸双生", "死之律者", "死生之律者", "爱莉希雅"]


def frame(sp):
    sp.reset_input_buffer()
    sp.write(b"G\n")
    buf = bytearray()
    t0 = time.time()
    while time.time() - t0 < 20:
        c = sp.read(65536)
        if not c:
            continue
        buf += c
        k = buf.rfind(END)
        if k > 0 and k - buf.find(HEADER) >= NEED:
            break
    raw = bytes(buf)
    i = raw.find(HEADER)
    k = raw.rfind(END)
    body = raw[i + len(HEADER):k].lstrip(b"\r\n")[:NEED]
    a = np.frombuffer(body, dtype="<u2").reshape(H, W)
    return np.stack(
        [((a >> 11) & 0x1F) << 3, ((a >> 5) & 0x3F) << 2, (a & 0x1F) << 3], -1
    ).astype(np.uint8)


sp = serial.Serial("COM3", 921600, timeout=0.2)
time.sleep(1.2)
sp.write(b"h\n")
time.sleep(0.8)

imgs = []
for i in range(5):
    sp.write(("k %d\n" % i).encode())
    time.sleep(0.8)
    img = Image.fromarray(frame(sp))
    img.save("%s\\skin%d.png" % (OUTDIR, i))
    imgs.append(img)
sp.close()

sc = 0.62
tw, th = int(W * sc), int(H * sc)
cols = 3
rows = (len(imgs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw + 18, rows * (th + 26) + 14), (8, 7, 12))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
for i, img in enumerate(imgs):
    c, r = i % cols, i // cols
    x, y = 12 + c * (tw + 12), 10 + r * (th + 26)
    sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x + 2, y + th + 5), NAMES[i], font=font, fill=(200, 196, 220))
sheet.save(OUTDIR + r"\skin-themes.png")
print("saved", OUTDIR + r"\skin-themes.png")
