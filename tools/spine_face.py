# -*- coding: utf-8 -*-
"""在模型直出的 96x120 小人上，重绘一张 1px 风格的脸（眼/嘴/腮红/刘海阴影）。

思路：先按肤色找到脸部包围盒 → 用肤色把原脸糊成平涂 → 画像素眼。
"""

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SRC = os.path.join(ROOT, "assets", "pixel", "spine96")
DST = os.path.join(ROOT, "assets", "pixel", "spine96")
OUTLINE = (28, 20, 34)


def skin_bbox(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    # 奶油肤色：亮度高、红绿差小（粉发 r-g≈40，肤色 r-g≈12）
    skin = (
        (al > 200)
        & (r > 222)
        & (g > 198)
        & (b > 186)
        & ((r - g) < 22)
        & ((r - b) < 32)
    )
    h, w = skin.shape
    keep = np.zeros_like(skin)
    keep[int(h * 0.15):int(h * 0.62), int(w * 0.22):int(w * 0.78)] = True
    skin &= keep
    ys, xs = np.nonzero(skin)
    if len(xs) < 80:
        return None
    # 去掉离群点（刘海/耳饰），取中位区间
    x0, x1 = int(np.percentile(xs, 6)), int(np.percentile(xs, 94))
    y0, y1 = int(np.percentile(ys, 6)), int(np.percentile(ys, 94))
    if x1 - x0 < 12 or y1 - y0 < 10:
        return None
    return x0, y0, x1, y1


def draw_face(img):
    box = skin_bbox(img)
    if not box:
        return img
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    # 取脸部中间色作为平涂色
    a = np.asarray(img).astype(int)
    reg = a[y0:y1 + 1, x0:x1 + 1]
    m = (reg[..., 3] > 200) & (reg[..., 0] > 205)
    if m.sum() < 20:
        return img
    skin = tuple(int(v) for v in np.median(reg[m][:, :3], axis=0))
    shade = tuple(max(0, c - 26) for c in skin)

    out = img.copy()
    d = ImageDraw.Draw(out)
    # 平涂脸
    d.ellipse((x0 - 1, y0 - 1, x1 + 1, y1 + 2), fill=skin + (255,))
    # 下巴阴影
    d.arc((x0 + 2, y1 - 6, x1 - 2, y1 + 4), 20, 160, fill=shade + (255,), width=1)

    cy = y0 + int(h * 0.52)
    ew, eh = 13, 10
    gap = 4
    cx = (x0 + x1) // 2
    for sx in (-1, 1):
        ex = cx + sx * (gap // 2 + ew // 2) - (ew // 2 if sx < 0 else -0)
        ex = cx - gap // 2 - ew if sx < 0 else cx + gap // 2
        # 眼白
        d.rectangle((ex, cy, ex + ew - 1, cy + eh - 1), fill=(252, 250, 255, 255))
        # 上睫毛
        d.rectangle((ex, cy, ex + ew - 1, cy + 1), fill=OUTLINE + (255,))
        d.rectangle((ex - 1, cy, ex - 1, cy + 2), fill=OUTLINE + (255,))
        # 虹膜
        icx = ex + ew // 2
        d.ellipse((icx - 4, cy + 1, icx + 3, cy + eh - 1), fill=(96, 108, 190, 255))
        d.ellipse((icx - 3, cy + 3, icx + 2, cy + eh - 1), fill=(52, 60, 130, 255))
        d.rectangle((icx - 3, cy + 2, icx - 2, cy + 3), fill=(255, 255, 255, 255))
        d.rectangle((icx + 1, cy + eh - 3, icx + 2, cy + eh - 2), fill=(190, 200, 240, 255))
        # 下睫毛
        d.line((ex + 1, cy + eh, ex + ew - 2, cy + eh), fill=shade + (255,))

    # 嘴
    my = cy + eh + 3
    d.rectangle((cx - 1, my, cx + 1, my), fill=(150, 90, 100, 255))
    # 腮红
    d.rectangle((x0 + 2, my - 2, x0 + 5, my - 1), fill=(240, 170, 180, 255))
    d.rectangle((x1 - 5, my - 2, x1 - 2, my - 1), fill=(240, 170, 180, 255))
    return out


def run():
    for f in sorted(os.listdir(SRC)):
        if not f.endswith(".png"):
            continue
        img = Image.open(os.path.join(SRC, f)).convert("RGBA")
        draw_face(img).save(os.path.join(DST, f))
    print("faces drawn")


if __name__ == "__main__":
    run()
