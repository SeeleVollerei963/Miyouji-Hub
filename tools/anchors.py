# -*- coding: utf-8 -*-
"""按"发际线"定位眼位：发际线 = 中央列中首次出现大片肤色的那一行。

眼睛落在发际线下方 4~14px，嘴在 +20px。比"脸框百分比"稳，因为脸框会被脖子/胸口带偏。
"""

import json
import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPR = os.path.join(ROOT, "assets", "pixel", "spine128")


def skin_mask(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    # 奶油肤色：R 略高于 G、G 略高于 B；粉发的 G 明显低于 R 且 G<B，会被排除
    return (
        (al > 200)
        & (r > 228)
        & (g > 204)
        & (b > 186)
        & ((r - g) < 24)
        & ((g - b) > -8)
        & ((b - g) < 24)
    )


def anchors_for(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    lum = (r * 299 + g * 587 + b * 114) // 1000
    skin = skin_mask(img)
    h, w = skin.shape
    ys, xs = np.nonzero(skin)
    if len(xs) < 60:
        return None
    x0, x1 = int(np.percentile(xs, 5)), int(np.percentile(xs, 95))
    cw = x1 - x0 + 1
    cx0, cx1 = x0 + int(cw * 0.18), x1 - int(cw * 0.18)
    # 中央列里最暗的一条带 = 眼睛（睫毛/虹膜比肤色暗得多，而头发在两侧）
    dark = (al > 200) & (lum < 150)
    band = dark[:, cx0:cx1 + 1].sum(1).astype(float)
    band[:int(h * 0.22)] = 0
    band[int(h * 0.62):] = 0
    if band.max() < 3:
        return None
    best, besty = -1.0, None
    for y in range(int(h * 0.22), int(h * 0.62) - 10):
        sc = band[y:y + 10].sum()
        if sc > best:
            best, besty = sc, y
    ey0, ey1 = besty, besty + 10
    my = min(h - 6, ey1 + 8)
    return {
        "eye": [x0 + int(cw * 0.06), ey0, x1 - int(cw * 0.06), ey1],
        "mouth": [(x0 + x1) // 2, my],
        "hair": ey0,
    }


def run():
    out, miss = {}, []
    for f in sorted(os.listdir(SPR)):
        if not f.endswith(".png"):
            continue
        name = f[:-4]
        a = anchors_for(Image.open(os.path.join(SPR, f)))
        if not a:
            miss.append(name)
        else:
            out[name] = a
    json.dump(out, open(os.path.join(ROOT, "assets", "pixel", "anchors.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    cols = 5
    rows_n = (len(out) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (128 * 3 + 10) + 10, rows_n * (160 * 3 + 20) + 10), (12, 10, 18))
    d = ImageDraw.Draw(sheet)
    for i, (name, a) in enumerate(sorted(out.items())):
        im = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA").resize((128 * 3, 160 * 3), Image.NEAREST)
        c, r = i % cols, i // cols
        x, y = 10 + c * (128 * 3 + 10), 10 + r * (160 * 3 + 20)
        sheet.paste(im, (x, y), im)
        ex0, ey0, ex1, ey1 = a["eye"]
        d.rectangle((x + ex0 * 3, y + ey0 * 3, x + ex1 * 3, y + ey1 * 3), outline=(90, 230, 120))
        mx, my = a["mouth"]
        d.rectangle((x + mx * 3 - 4, y + my * 3 - 4, x + mx * 3 + 4, y + my * 3 + 4), outline=(255, 90, 90))
    sheet.save(os.path.join(ROOT, "assets", "pixel", "anchors-check.png"))
    print("ok", len(out), "miss", miss)


if __name__ == "__main__":
    run()
