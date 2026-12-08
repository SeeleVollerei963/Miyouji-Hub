# -*- coding: utf-8 -*-
"""贴脸部件试做：在 128x160 像素小人的眼部贴上模型自带的 卖萌-眼睛（><）。"""

import os

import numpy as np
from PIL import Image

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPR = os.path.join(ROOT, "assets", "pixel", "spine128")
PARTS = os.path.join(ROOT, "assets", "spine", "parts", "seele")
OUT = os.path.join(ROOT, "assets", "pixel", "face-test")


def eye_band(img):
    """在脸部范围里找最暗的一横条（眼睛）。"""
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 222) & (g > 198) & (b > 186) & ((r - g) < 22) & ((r - b) < 32)
    h, w = skin.shape
    keep = np.zeros_like(skin)
    keep[int(h * 0.14):int(h * 0.55), int(w * 0.22):int(w * 0.78)] = True
    ys, xs = np.nonzero(skin & keep)
    if len(xs) < 60:
        return None
    fx0, fx1 = int(np.percentile(xs, 8)), int(np.percentile(xs, 92))
    fy0, fy1 = int(np.percentile(ys, 8)), int(np.percentile(ys, 92))

    lum = a[..., :3] @ np.array([0.299, 0.587, 0.114])
    dark = (lum < 110) & (al > 200)
    sub = dark[fy0:fy1 + 1, fx0:fx1 + 1]
    if sub.sum() < 20:
        return None
    yy, xx = np.nonzero(sub)
    return fx0 + int(np.percentile(xx, 5)), fy0 + int(np.percentile(yy, 5)), \
        fx0 + int(np.percentile(xx, 95)), fy0 + int(np.percentile(yy, 95))


def put_eyes(sprite, part_path, out_path):
    band = eye_band(sprite)
    if not band:
        print("no band")
        return
    x0, y0, x1, y1 = band
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    part = Image.open(part_path).convert("RGBA")
    scale = (bw * 1.35) / part.width
    pw = max(4, int(round(part.width * scale)))
    ph = max(3, int(round(part.height * scale)))
    part = part.resize((pw, ph), Image.LANCZOS)

    art = sprite.copy().convert("RGBA")
    # 先用肤色抹掉原来的眼睛
    a = np.asarray(art).astype(int)
    patch = a[y0 - 1:y1 + 2, x0 - 1:x1 + 2]
    m = (patch[..., 3] > 200) & (patch[..., 0] > 200)
    skin = tuple(int(v) for v in np.median(patch[m][:, :3], axis=0)) if m.sum() > 12 else (252, 240, 232)
    from PIL import ImageDraw

    d = ImageDraw.Draw(art)
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=skin + (255,))
    px = (bw - pw) // 2 + x0
    py = y0 + (bh - ph) // 2
    art.paste(part, (px, py), part)
    art.save(out_path)
    print("wrote", out_path, "band", band, "part", (pw, ph))


def run():
    os.makedirs(OUT, exist_ok=True)
    for name in ("seele_01", "elysia_02"):
        spr = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA")
        put_eyes(spr, os.path.join(PARTS, "卖萌_眼睛.png"), os.path.join(OUT, name + "_happy.png"))
        # 对照图
        cmp = Image.new("RGBA", (128 * 2 * 3, 160 * 3), (12, 10, 18, 255))
        cmp.paste(spr.resize((128 * 3, 160 * 3), Image.NEAREST), (0, 0))
        cmp.paste(Image.open(os.path.join(OUT, name + "_happy.png")).resize((128 * 3, 160 * 3), Image.NEAREST), (128 * 3, 0))
        cmp.save(os.path.join(OUT, name + "_cmp.png"))


if __name__ == "__main__":
    run()
