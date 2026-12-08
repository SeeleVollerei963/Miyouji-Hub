# -*- coding: utf-8 -*-
"""从 Spine 模型封面（官方 Q 版站立图）裁出每个角色，降采样成 64x80 像素小人。

思路：封面就是模型在默认姿态下的渲染图，直接取它 → 抠背景（105 灰 + 十字线）
→ 逐角色连通域 → 等比缩到 60x76 → 15 色量化 → 补 1px 深色描边。
"""

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPINE = os.path.join(ROOT, "assets", "spine")
OUT = os.path.join(ROOT, "assets", "pixel", "spine")
W, H = 64, 80
INNER_W, INNER_H = 60, 76
OUTLINE = (26, 20, 34)
MAX_COLORS = 15


def mask_of(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = np.abs(a - 105).max(-1) < 16          # 105 灰底
    m = (~bg).astype(np.uint8) * 255
    m = Image.fromarray(m)
    m = m.filter(ImageFilter.MinFilter(3))      # 去掉 1px 十字线
    m = m.filter(ImageFilter.MaxFilter(3))      # 补回边缘
    return m


def components(mask, min_area=2500):
    """返回 [(x0,y0,x1,y1,area)]，按从上到下、从左到右排序。"""
    m = mask.point(lambda v: 255 if v > 128 else 0)
    w, h = m.size
    px = m.load()
    seen = np.zeros((h, w), dtype=bool)
    boxes = []
    for y in range(h):
        for x in range(w):
            if px[x, y] == 0 or seen[y, x]:
                continue
            stack = [(x, y)]
            seen[y, x] = True
            xs, ys = [], []
            while stack:
                cx, cy = stack.pop()
                xs.append(cx)
                ys.append(cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and px[nx, ny]:
                        seen[ny, nx] = True
                        stack.append((nx, ny))
            area = len(xs)
            if area >= min_area:
                boxes.append((min(xs), min(ys), max(xs), max(ys), area))
    boxes.sort(key=lambda b: (b[1] // 120, b[0]))
    return boxes


def shrink(img):
    """等比缩到 INNER 框内（LANCZOS），再 15 色量化。"""
    w, h = img.size
    s = min(INNER_W / w, INNER_H / h)
    nw, nh = max(1, int(round(w * s))), max(1, int(round(h * s)))
    small = img.resize((nw, nh), Image.LANCZOS)

    rgb = small.convert("RGB")
    q = rgb.quantize(colors=MAX_COLORS, method=Image.MEDIANCUT, dither=Image.NONE)
    q = q.convert("RGB")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = (W - nw) // 2, H - nh - 2
    # 用原图 alpha 做透明掩码（缩略后 alpha 也做了 LANCZOS）
    alpha = small.split()[-1].point(lambda v: 255 if v > 110 else 0)
    art = q.convert("RGBA")
    art.putalpha(alpha)
    canvas.paste(art, (ox, oy), art)

    # 1px 描边
    a = canvas.split()[-1]
    grown = a.filter(ImageFilter.MaxFilter(3))
    edge = Image.fromarray(np.where(np.asarray(grown) > np.asarray(a), 255, 0).astype(np.uint8))
    ink = Image.new("RGBA", (W, H), OUTLINE + (255,))
    canvas = Image.composite(ink, canvas, edge.point(lambda v: 255 if v > 128 else 0).convert("1").convert("L"))
    return canvas


def run():
    os.makedirs(OUT, exist_ok=True)
    report = []
    for name in ("seele", "elysia"):
        cover = Image.open(os.path.join(SPINE, name, "封面.png")).convert("RGB")
        boxes = components(mask_of(cover))
        for i, (x0, y0, x1, y1, area) in enumerate(boxes, 1):
            crop = cover.crop((x0 - 2, y0 - 2, x1 + 3, y1 + 3))
            # 用 mask 裁掉背景，避免灰底入画
            m = mask_of(crop)
            rgba = crop.convert("RGBA")
            rgba.putalpha(m)
            spr = shrink(rgba)
            path = os.path.join(OUT, "%s_%02d.png" % (name, i))
            spr.save(path)
            report.append((path, spr.getbbox()))
    print("characters:", len(report))
    for p, bb in report:
        print(" ", os.path.basename(p), bb)


if __name__ == "__main__":
    run()
