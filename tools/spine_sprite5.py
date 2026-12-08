# -*- coding: utf-8 -*-
"""封面 → 96x120 像素小人（面积均值 + 15 色量化 + 1px 描边）。"""

import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPINE = os.path.join(ROOT, "assets", "spine")
OUT = os.path.join(ROOT, "assets", "pixel", "spine128")
W, H = 128, 160
INNER_W, INNER_H = 120, 150
OUTLINE = (26, 20, 34)
NCOLORS = 13
BG = 105


def char_mask(im, tol=20):
    a = np.asarray(im.convert("RGB")).astype(int)
    d = np.abs(a - BG).max(-1)
    m = (d > tol).astype(np.uint8) * 255
    return Image.fromarray(m).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))


def components(mask, min_area=2500):
    m = mask.point(lambda v: 255 if v > 128 else 0)
    w, h = m.size
    px = m.load()
    seen = np.zeros((h, w), dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if px[x, y] == 0 or seen[y, x]:
                continue
            st = [(x, y)]
            seen[y, x] = True
            xs, ys = [], []
            while st:
                cx, cy = st.pop()
                xs.append(cx)
                ys.append(cy)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and px[nx, ny]:
                        seen[ny, nx] = True
                        st.append((nx, ny))
            if len(xs) >= min_area:
                out.append((min(xs), min(ys), max(xs), max(ys)))
    out.sort(key=lambda b: (b[1] // 120, b[0]))
    return out


def prep(rgba):
    a = np.asarray(rgba.convert("RGBA")).astype(np.float32)
    d = np.abs(a[..., :3] - BG).max(-1)
    al = a[..., 3]
    al = np.where(d < 26, 0, al)
    al = np.where(al < 140, 0, 255)
    # 预乘，避免缩放后边缘发黑
    pm = a[..., :3] * (al[..., None] / 255.0)
    pm = np.dstack([pm, al])
    return Image.fromarray(pm.astype(np.uint8))


def build(rgba):
    """rgba 已预乘，缩放到 INNER 内后解预乘。"""
    w, h = rgba.size
    s = min(INNER_W / w, INNER_H / h)
    tw, th = max(1, int(round(w * s))), max(1, int(round(h * s)))
    small = rgba.resize((tw, th), Image.BOX)
    a = np.asarray(small).astype(np.float32)
    al = a[..., 3:4] / 255.0
    rgb = np.where(al > 0.01, a[..., :3] / np.maximum(al, 0.01), 0)
    # 提亮一档：手表上有 60% 黑色压罩，原图直接搬会发闷
    rgb = np.clip((rgb - 12.0) * 1.14 + 14.0, 0, 255)
    # 眼睛提亮：脸部区域里把接近白色的眼白再提一档，彩色虹膜加一点饱和
    hh, ww = rgb.shape[:2]
    fy0, fy1 = int(hh * 0.20), int(hh * 0.55)
    fx0, fx1 = int(ww * 0.22), int(ww * 0.78)
    face = rgb[fy0:fy1, fx0:fx1]
    if face.size:
        mx = face.max(2).astype(np.float32)
        mn = face.min(2).astype(np.float32)
        sat = np.where(mx > 1, (mx - mn) / np.maximum(mx, 1), 0)
        white = (mx > 200) & (sat < 0.16)
        iris = (sat > 0.30) & (mx < 190)
        face[white] = np.clip(face[white] * 1.08 + 6, 0, 255)
        if iris.any():
            grey = face[iris].mean(1, keepdims=True)
            face[iris] = np.clip(grey + (face[iris] - grey) * 1.30, 0, 255)
        rgb[fy0:fy1, fx0:fx1] = face
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    art = Image.fromarray(np.dstack([rgb, a[..., 3].astype(np.uint8)]))

    q = art.convert("RGB").quantize(colors=NCOLORS, method=Image.MEDIANCUT, dither=Image.NONE)
    piece = q.convert("RGBA")
    piece.putalpha(art.split()[-1])

    # 墨迹回填：块内存在很暗的像素（眼睛/睫毛/描边）时，把它压回输出，避免被平均掉
    src = np.asarray(rgba).astype(np.float32)
    sh, sw = src.shape[:2]
    off_x, off_y = (W - tw) // 2, H - th - 2
    out = np.asarray(piece).copy()
    lum_src = src[..., :3] @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    for y in range(th):
        y0, y1 = int(y * sh / th), max(int(y * sh / th) + 1, int((y + 1) * sh / th))
        for x in range(tw):
            x0, x1 = int(x * sw / tw), max(int(x * sw / tw) + 1, int((x + 1) * sw / tw))
            blk = src[y0:y1, x0:x1]
            lb = lum_src[y0:y1, x0:x1]
            ab = blk[..., 3]
            dark = (lb < 88) & (ab > 200)
            if dark.sum() >= 2:
                col = blk[dark][:, :3].mean(0)
                out[y, x, :3] = np.clip(col, 0, 255).astype(np.uint8)
                out[y, x, 3] = 255
    piece = Image.fromarray(out)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(piece, ((W - tw) // 2, H - th - 2), piece)

    m = np.asarray(canvas.split()[-1])
    grown = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)))
    edge = (grown > 128) & (m <= 128)
    base = np.asarray(canvas).copy()
    base[edge] = (OUTLINE[0], OUTLINE[1], OUTLINE[2], 255)
    return Image.fromarray(base)


def run():
    os.makedirs(OUT, exist_ok=True)
    for name in ("seele", "elysia"):
        cover = Image.open(os.path.join(SPINE, name, "封面.png")).convert("RGB")
        for i, (x0, y0, x1, y1) in enumerate(components(char_mask(cover)), 1):
            crop = cover.crop((x0 - 1, y0 - 1, x1 + 2, y1 + 2)).convert("RGBA")
            crop.putalpha(char_mask(crop))
            build(prep(crop)).save(os.path.join(OUT, "%s_%02d.png" % (name, i)))
    print("done", OUT)


if __name__ == "__main__":
    run()
