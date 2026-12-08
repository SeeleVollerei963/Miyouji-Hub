# -*- coding: utf-8 -*-
"""把真机抓下来的 7 张页面拼成一张对比图。"""
import os

from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\v2\pages-contact.png"

items = [
    ("0-face.png", "表盘"),
    ("1-resin.png", "树脂 / 委托"),
    ("2-event.png", "事件"),
    ("3-voice.png", "语音"),
    ("4-skin.png", "皮肤"),
    ("selftest.png", "开机自检"),
    ("6-settings.png", "设置"),
]

sc = 0.62
tw, th = int(410 * sc), int(502 * sc)
cols = 4
rows = (len(items) + cols - 1) // cols
pad, gap = 14, 12
sheet = Image.new(
    "RGB", (cols * (tw + gap) + pad - gap + pad, rows * (th + 28 + gap) + pad), (8, 7, 12)
)
d = ImageDraw.Draw(sheet)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
for i, (fn, label) in enumerate(items):
    p = os.path.join(BASE, fn)
    if not os.path.exists(p):
        continue
    img = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
    c, r = i % cols, i // cols
    x = pad + c * (tw + gap)
    y = pad + r * (th + 28 + gap)
    sheet.paste(img, (x, y))
    d.text((x + 2, y + th + 7), label, font=FONT, fill=(190, 188, 210))

sheet.save(OUT)
print("saved", OUT, sheet.size)
