# -*- coding: utf-8 -*-
"""在模型直出的小人脸上画 1px 风格的眼睛（只在眼窝局部平涂，保留刘海）。"""

import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
DIR = os.path.join(ROOT, "assets", "pixel", "spine96")
OUTLINE = (28, 20, 34)
SKIN_FALLBACK = (252, 238, 228)


def skin_bbox(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 222) & (g > 198) & (b > 186) & ((r - g) < 22) & ((r - b) < 32)
    h, w = skin.shape
    keep = np.zeros_like(skin)
    keep[int(h * 0.16):int(h * 0.60), int(w * 0.24):int(w * 0.76)] = True
    skin &= keep
    ys, xs = np.nonzero(skin)
    if len(xs) < 80:
        return None
    return (
        int(np.percentile(xs, 6)),
        int(np.percentile(ys, 6)),
        int(np.percentile(xs, 94)),
        int(np.percentile(ys, 94)),
    )


def draw_face(img):
    box = skin_bbox(img)
    if not box:
        return img
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    out = img.copy()
    d = ImageDraw.Draw(out)
    arr = np.asarray(out).astype(int)

    cy = y0 + int(h * 0.50)
    ew, eh = 12, 9
    cx = (x0 + x1) // 2
    for sx in (-1, 1):
        ex = cx - ew - 1 if sx < 0 else cx + 1
        # 眼窝局部平涂（把原来糊掉的眼睛抹平，不动刘海）
        patch = arr[max(0, cy - 2):cy + eh + 3, max(0, ex - 1):ex + ew + 1]
        m = patch[..., 3] > 200
        skin = (
            tuple(int(v) for v in np.median(patch[m][:, :3], axis=0)) if m.sum() > 12 else SKIN_FALLBACK
        )
        d.rectangle((ex - 1, cy - 2, ex + ew, cy + eh + 2), fill=skin + (255,))
        # 眼白
        d.rectangle((ex, cy, ex + ew - 1, cy + eh - 1), fill=(253, 251, 255, 255))
        # 上睫毛
        d.rectangle((ex, cy, ex + ew - 1, cy + 1), fill=OUTLINE + (255,))
        d.rectangle((ex - 1, cy, ex - 1, cy + 2), fill=OUTLINE + (255,))
        # 虹膜 + 高光
        icx = ex + ew // 2
        d.ellipse((icx - 4, cy + 1, icx + 3, cy + eh - 1), fill=(120, 132, 214, 255))
        d.ellipse((icx - 3, cy + 3, icx + 2, cy + eh - 1), fill=(58, 66, 140, 255))
        d.rectangle((icx - 3, cy + 2, icx - 2, cy + 3), fill=(255, 255, 255, 255))
        # 下眼线
        d.line((ex + 1, cy + eh, ex + ew - 2, cy + eh), fill=(214, 190, 186, 255))

    my = cy + eh + 4
    d.rectangle((cx - 1, my, cx + 1, my), fill=(168, 96, 104, 255))
    d.rectangle((x0 + 2, my - 2, x0 + 4, my - 1), fill=(244, 176, 186, 255))
    d.rectangle((x1 - 4, my - 2, x1 - 2, my - 1), fill=(244, 176, 186, 255))
    return out


def run():
    for f in sorted(os.listdir(DIR)):
        if not f.endswith(".png"):
            continue
        img = Image.open(os.path.join(DIR, f)).convert("RGBA")
        draw_face(img).save(os.path.join(DIR, f))
    print("faces drawn")


if __name__ == "__main__":
    run()
