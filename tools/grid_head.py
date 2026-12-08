# -*- coding: utf-8 -*-
"""把一张 128x160 小人的头部放大 8 倍并打上坐标刻度，用于人工读眼位/嘴位。"""

import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPR = ROOT + r"\assets\pixel\spine128"

name = sys.argv[1] if len(sys.argv) > 1 else "seele_01"
img = Image.open(SPR + "\\" + name + ".png").convert("RGBA")

x0, y0, x1, y1 = 24, 28, 104, 96
S = 8
crop = img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
canvas = Image.new("RGB", (crop.width + 46, crop.height + 34), (16, 14, 22))
canvas.paste(crop, (40, 26), crop)
d = ImageDraw.Draw(canvas)
font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)

for gx in range(x0, x1 + 1, 4):
    px = 40 + (gx - x0) * S
    col = (90, 84, 110) if gx % 8 else (170, 160, 190)
    d.line((px, 26, px, 26 + crop.height), fill=col, width=1)
    if gx % 8 == 0:
        d.text((px - 8, 6), str(gx), font=font, fill=(210, 200, 220))
for gy in range(y0, y1 + 1, 4):
    py = 26 + (gy - y0) * S
    col = (90, 84, 110) if gy % 8 else (170, 160, 190)
    d.line((40, py, 40 + crop.width, py), fill=col, width=1)
    if gy % 8 == 0:
        d.text((6, py - 7), str(gy), font=font, fill=(210, 200, 220))

out = ROOT + r"\assets\pixel\grid-" + name + ".png"
canvas.save(out)
print(out, canvas.size)
