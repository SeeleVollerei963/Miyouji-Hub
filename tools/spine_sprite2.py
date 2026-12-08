# -*- coding: utf-8 -*-
"""封面 → 64x80 像素小人（v2：去光晕、两段缩放、提饱和、12 色）。"""

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPINE = os.path.join(ROOT, "assets", "spine")
OUT = os.path.join(ROOT, "assets", "pixel", "spine")
W, H = 64, 80
INNER_W, INNER_H = 58, 74
OUTLINE = (24, 18, 32)
NCOLORS = 12
BG = 105


def char_mask(im, tol=20):
    a = np.asarray(im.convert("RGB")).astype(int)
    d = np.abs(a - BG).max(-1)
    m = (d > tol).astype(np.uint8) * 255
    img = Image.fromarray(m).filter(ImageFilter.MinFilter(3))
    img = img.filter(ImageFilter.MaxFilter(3))
    return img


def components(mask, min_area=2500):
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
            if len(xs) >= min_area:
                boxes.append((min(xs), min(ys), max(xs), max(ys), len(xs)))
    boxes.sort(key=lambda b: (b[1] // 120, b[0]))
    return boxes


def punch_alpha(rgba, tol=130):
    """把接近灰底的像素判为透明，去掉描边外围的光晕。"""
    a = np.asarray(rgba.convert("RGBA")).astype(int)
    d = np.abs(a[..., :3] - BG).max(-1)
    alpha = np.asarray(rgba.split()[-1]).astype(int)
    alpha = np.where(d < 26, 0, alpha)
    alpha = np.where(alpha < tol, 0, alpha)
    out = rgba.copy()
    out.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    return out


def two_step(rgba, target_w, target_h):
    w, h = rgba.size
    s = min(target_w / w, target_h / h)
    mid_w, mid_h = max(1, int(round(w * s * 2))), max(1, int(round(h * s * 2)))
    a = rgba.resize((mid_w, mid_h), Image.LANCZOS)
    return a.resize((max(1, int(round(w * s))), max(1, int(round(h * s)))), Image.BOX)


def saturate(img, k=1.18):
    a = np.asarray(img.convert("RGB")).astype(float)
    g = a.mean(-1, keepdims=True)
    a = np.clip(g + (a - g) * k, 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def build(rgba, box):
    art = two_step(rgba, INNER_W, INNER_H)
    nw, nh = art.size
    rgb = saturate(art.convert("RGB"))
    q = rgb.quantize(colors=NCOLORS, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = (W - nw) // 2, H - nh - 2
    alpha = art.split()[-1].point(lambda v: 255 if v > 120 else 0)
    piece = q.convert("RGBA")
    piece.putalpha(alpha)
    canvas.paste(piece, (ox, oy), piece)

    # 1px 深色描边
    a = np.asarray(canvas.split()[-1])
    grown = np.asarray(Image.fromarray(a).filter(ImageFilter.MaxFilter(3)))
    edge = np.where((grown > 128) & (a <= 128), 255, 0).astype(np.uint8)
    ink = np.zeros((H, W, 4), dtype=np.uint8)
    ink[..., 0], ink[..., 1], ink[..., 2] = OUTLINE
    ink[..., 3] = edge
    base = np.asarray(canvas).copy()
    base[edge > 0] = ink[edge > 0]
    return Image.fromarray(base)


def run():
    os.makedirs(OUT, exist_ok=True)
    for name in ("seele", "elysia"):
        cover = Image.open(os.path.join(SPINE, name, "封面.png")).convert("RGB")
        boxes = components(char_mask(cover))
        for i, (x0, y0, x1, y1, _) in enumerate(boxes, 1):
            crop = cover.crop((x0 - 1, y0 - 1, x1 + 2, y1 + 2)).convert("RGBA")
            m = char_mask(crop)
            crop.putalpha(m)
            crop = punch_alpha(crop)
            spr = build(crop, (x0, y0, x1, y1))
            spr.save(os.path.join(OUT, "%s_%02d.png" % (name, i)))
    print("done", OUT)


if __name__ == "__main__":
    run()
