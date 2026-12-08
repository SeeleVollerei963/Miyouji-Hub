# -*- coding: utf-8 -*-
"""封面 → 64x80 像素小人（v4：面积均值 + "墨迹覆盖率"保住眼睛与线条）。"""

import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPINE = os.path.join(ROOT, "assets", "spine")
OUT = os.path.join(ROOT, "assets", "pixel", "spine")
W, H = 64, 80
INNER_W, INNER_H = 58, 74
OUTLINE = (24, 18, 32)
NCOLORS = 14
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


def punch_alpha(rgba):
    a = np.asarray(rgba.convert("RGBA")).astype(int)
    d = np.abs(a[..., :3] - BG).max(-1)
    al = np.asarray(rgba.split()[-1]).astype(int)
    al = np.where(d < 26, 0, al)
    al = np.where(al < 130, 0, al)
    out = rgba.copy()
    out.putalpha(Image.fromarray(al.astype(np.uint8)))
    return out


def resize_art(rgba, tw, th):
    """面积均值做底，块内"墨迹"占比高时用墨色覆盖（保住眼睛/睫毛/阴影线）。"""
    src = np.asarray(rgba).astype(np.float32)
    sh, sw = src.shape[:2]
    rgb = src[..., :3]
    alpha = src[..., 3]
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    ink = (lum < 128) & (alpha > 128)

    out = np.zeros((th, tw, 4), dtype=np.uint8)
    for y in range(th):
        y0, y1 = int(y * sh / th), max(int(y * sh / th) + 1, int((y + 1) * sh / th))
        for x in range(tw):
            x0, x1 = int(x * sw / tw), max(int(x * sw / tw) + 1, int((x + 1) * sw / tw))
            blk = src[y0:y1, x0:x1]
            ab = blk[..., 3]
            cover = (ab > 128).mean()
            if cover < 0.35:
                continue
            vis = blk[ab > 128]
            inkf = ink[y0:y1, x0:x1][ab > 128]
            if inkf.size and inkf.mean() > 0.42:
                col = vis[inkf][:, :3].mean(0)
            else:
                col = vis[:, :3].mean(0)
            out[y, x, :3] = np.clip(col, 0, 255).astype(np.uint8)
            out[y, x, 3] = 255
    return Image.fromarray(out)


def build(rgba):
    w, h = rgba.size
    s = min(INNER_W / w, INNER_H / h)
    tw, th = max(1, int(round(w * s))), max(1, int(round(h * s)))
    art = resize_art(rgba, tw, th)

    q = art.convert("RGB").quantize(colors=NCOLORS, method=Image.MEDIANCUT, dither=Image.NONE)
    piece = q.convert("RGBA")
    piece.putalpha(art.split()[-1])

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(piece, ((W - tw) // 2, H - th - 2), piece)

    a = np.asarray(canvas.split()[-1])
    grown = np.asarray(Image.fromarray(a).filter(ImageFilter.MaxFilter(3)))
    edge = (grown > 128) & (a <= 128)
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
            build(punch_alpha(crop)).save(os.path.join(OUT, "%s_%02d.png" % (name, i)))
    print("done")


if __name__ == "__main__":
    run()
