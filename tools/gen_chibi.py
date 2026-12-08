#!/usr/bin/env python3
"""从四皮肤概念图裁一个 Q 版小人，按背景色去底、缩放到 96x120，输出 RGB565 C 数组。"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "watch-skins-mock.png"
OUT = ROOT / "watch" / "src" / "chibi_data.h"
PREVIEW = ROOT / "docs" / "chibi_preview.png"

CROP = (95, 45, 225, 275)   # 第一个皮肤卡片里的小人
TOL = 10                    # 每通道容差；头发与背景差 ~30，不会被误删
KEY = 0xF81F


def rgb565(r, g, b):
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def main():
    im = Image.open(SRC).convert("RGB").crop(CROP)
    w, h = im.size
    px = im.load()
    bg = px[0, 0]
    print("bg", bg, "crop", im.size)

    # 逐像素按背景色去底（不做连通性判断，避免头发围住的背景残留成色块）
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            mask[y][x] = abs(r - bg[0]) > TOL or abs(g - bg[1]) > TOL or abs(b - bg[2]) > TOL

    xs = [x for y in range(h) for x in range(w) if mask[y][x]]
    ys = [y for y in range(h) for x in range(w) if mask[y][x]]
    x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
    cw, ch = x1 - x0, y1 - y0
    scale = 120.0 / ch
    tw, th = max(1, round(cw * scale)), 120
    if tw > 96:
        scale = 96.0 / cw
        tw, th = 96, max(1, round(ch * scale))
    print("bbox", (x0, y0, x1, y1), "->", (tw, th))

    canvas = Image.new("RGB", (96, 120), (255, 0, 255))
    for y in range(th):
        sy = y0 + min(ch - 1, int(y / scale))
        for x in range(tw):
            sx = x0 + min(cw - 1, int(x / scale))
            if mask[sy][sx]:
                canvas.putpixel(((96 - tw) // 2 + x, (120 - th) // 2 + y), px[sx, sy])

    vals = []
    for y in range(120):
        for x in range(96):
            r, g, b = canvas.getpixel((x, y))
            vals.append(KEY if (r, g, b) == (255, 0, 255) else rgb565(r, g, b))

    lines = [
        "#pragma once",
        "#include <Arduino.h>",
        "#define CHIBI_W 96",
        "#define CHIBI_H 120",
        "// YuShengYouLing chibi, RGB565, 0xF81F transparent key, RAM array",
        "static const uint16_t chibiPixels[CHIBI_W*CHIBI_H] = {",
    ]
    for i in range(0, len(vals), 16):
        lines.append(",".join("0x%04X" % v for v in vals[i:i + 16]) + ",")
    lines.append("};")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    canvas.resize((96 * 4, 120 * 4), Image.NEAREST).save(PREVIEW)
    print("wrote", OUT, "preview", PREVIEW)


if __name__ == "__main__":
    main()
