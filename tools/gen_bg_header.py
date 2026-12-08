# -*- coding: utf-8 -*-
"""把一张背景帧转成 LVGL 可直接用的 RGB565 数组头文件。"""
import sys

import numpy as np
from PIL import Image

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\docs\bg-pack\tree30\f_000030.jpg"
OUT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bg_default.h"
W, H = 410, 502

img = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
a = np.asarray(img).astype(np.uint16)
# 压暗一点，保证前景文字可读
a = (a * 0.82).astype(np.uint16)
rgb565 = ((a[:, :, 0] >> 3) << 11) | ((a[:, :, 1] >> 2) << 5) | (a[:, :, 2] >> 3)
flat = rgb565.astype("<u2").tobytes()

lines = [
    "// 自动生成：seele-agest/tools/gen_bg_header.py",
    "// 背景帧 tree30/f_000030.jpg → RGB565 410x502（已完成压暗 0.82）",
    "#pragma once",
    "#include <stdint.h>",
    "#define BG_DEFAULT_W %d" % W,
    "#define BG_DEFAULT_H %d" % H,
]
body = []
for i in range(0, len(flat), 16):
    chunk = flat[i:i + 16]
    body.append(",".join("0x%02X" % b for b in chunk))
lines.append("static const uint8_t BG_DEFAULT_RGB565[%d] = {" % len(flat))
lines.append(",\n".join(body))
lines.append("};")
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("wrote", OUT, len(flat), "bytes")
