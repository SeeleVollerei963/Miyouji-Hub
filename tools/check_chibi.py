import re
import numpy as np
from PIL import Image

HDR = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\skins_data.h"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\chibi_fw_check.png"

h = open(HDR, encoding="utf-8").read()

m = re.search(r"pal_yusheng\[16\]\s*=\s*\{(.*?)\};", h, re.S)
pal16 = [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{1,4})", m.group(1))]

m2 = re.search(r"px_yusheng\[EXPR_COUNT\]\[\d+\]\s*=\s*\{(.*)", h, re.S)
body = m2.group(1)
px = [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", body)][: 48 * 60 // 2]
print("bytes", len(px), "expect", 48 * 60 // 2)

W, H = 48, 60
idx = []
for y in range(H):
    for x in range(0, W, 2):
        b = px[y * W // 2 + x // 2]
        idx += [b >> 4, b & 0xF]
a = np.array(idx).reshape(H, W)
print("nonzero frac", (a > 0).mean(), "uniq", sorted(set(idx)))

rgb = np.zeros((H, W, 3), np.uint8)
for i in range(16):
    c = pal16[i]
    rgb[a == i] = ((c >> 11) << 3, ((c >> 5) & 0x3F) << 2, (c & 0x1F) << 3)
Image.fromarray(rgb).resize((W * 5, H * 5), Image.NEAREST).save(OUT)
print("saved", OUT)
