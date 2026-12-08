# -*- coding: utf-8 -*-
"""生成表情帧：在模型直出的小人上贴模型自带的眼睛部件。

- happy：seele 用 卖萌-眼睛（>< 一对）；elysia 用 L/R_眼_卖萌 对称贴
- blink：seele 手绘两条下弯线；elysia 用 L/R_闭眼
- 其余表情沿用 idle 底图
"""

import os
import re

import numpy as np
from PIL import Image, ImageDraw

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPR = os.path.join(ROOT, "assets", "pixel", "spine128")
PARTS = os.path.join(ROOT, "assets", "spine", "parts")
OUT = os.path.join(ROOT, "assets", "pixel", "spine128_expr")

SKINS = [
    ("seele_01", "seele"),
    ("seele_02", "seele"),
    ("seele_03", "seele"),
    ("seele_04", "seele"),
    ("elysia_01", "elysia"),
    ("elysia_02", "elysia"),
    ("elysia_03", "elysia"),
    ("elysia_04", "elysia"),
    ("elysia_05", "elysia"),
    ("elysia_06", "elysia"),
]
EXPRS = ["idle", "blink", "happy", "think", "sleepy", "listen", "wave"]


def eye_band(img):
    a = np.asarray(img.convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 218) & (g > 194) & (b > 182) & ((r - g) < 24) & ((r - b) < 34)
    h, w = skin.shape
    keep = np.zeros_like(skin)
    keep[int(h * 0.12):int(h * 0.58), int(w * 0.20):int(w * 0.80)] = True
    ys, xs = np.nonzero(skin & keep)
    if len(xs) < 60:
        return None
    fx0, fx1 = int(np.percentile(xs, 10)), int(np.percentile(xs, 90))
    fy0, fy1 = int(np.percentile(ys, 10)), int(np.percentile(ys, 90))
    if fx1 - fx0 < 8 or fy1 - fy0 < 8:
        return None

    # 眼睛的瞳孔是脸上唯一"有颜色（高饱和）"的区域，用它定位最稳
    mx = a[..., :3].max(-1)
    mn = a[..., :3].min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    iris = (al > 200) & (sat > 0.30) & (mx > 40) & (mx < 250)
    gx0, gx1 = fx0 + int((fx1 - fx0) * 0.10), fx1 - int((fx1 - fx0) * 0.10)
    gy0, gy1 = fy0 + int((fy1 - fy0) * 0.15), fy0 + int((fy1 - fy0) * 0.85)
    sub = iris[gy0:gy1 + 1, gx0:gx1 + 1]
    if sub.sum() < 20:
        return None
    yy, xx = np.nonzero(sub)
    bx0 = gx0 + int(np.percentile(xx, 3))
    bx1 = gx0 + int(np.percentile(xx, 97))
    by0 = gy0 + int(np.percentile(yy, 3))
    by1 = gy0 + int(np.percentile(yy, 97))
    # 夹紧到脸部合理区间，避免把刘海/发饰算进来
    ymid_lo = int(h * 0.30)
    ymid_hi = int(h * 0.52)
    if by1 - by0 > 18 or by0 < ymid_lo or by1 > ymid_hi:
        cy_y = (ymid_lo + ymid_hi) // 2
        by0, by1 = cy_y - 5, cy_y + 5
    if bx1 - bx0 < 14:
        cxc = int(w * 0.5)
        bx0, bx1 = cxc - 16, cxc + 16
    return bx0, by0, bx1, by1


def skin_color(img, box):
    x0, y0, x1, y1 = box
    a = np.asarray(img).astype(int)[y0:y1 + 1, x0:x1 + 1]
    m = (a[..., 3] > 200) & (a[..., 0] > 200)
    if m.sum() < 10:
        return (252, 240, 232)
    return tuple(int(v) for v in np.median(a[m][:, :3], axis=0))


def erase(img, box, color):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=color + (255,))


def load_part(kind, name):
    p = os.path.join(PARTS, kind, name + ".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def paste_scaled(dst, part, cx, cy, tw):
    if part is None:
        return
    s = tw / part.width
    pw, ph = max(3, int(round(part.width * s))), max(3, int(round(part.height * s)))
    part = part.resize((pw, ph), Image.LANCZOS)
    dst.paste(part, (int(cx - pw / 2), int(cy - ph / 2)), part)


def make(name, kind, expr):
    base = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA")
    if expr == "idle":
        return base
    band = eye_band(base)
    if not band:
        return base
    x0, y0, x1, y1 = band
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    art = base.copy()
    if expr == "happy":
        if kind == "seele":
            paste_scaled(art, load_part("seele", "卖萌_眼睛"), cx, cy + 1, int(bw * 1.05))
        else:
            half = int(bw * 0.42)
            paste_scaled(art, load_part("elysia", "L_眼_卖萌"), x0 + half // 2 + 1, cy, half)
            paste_scaled(art, load_part("elysia", "R_眼_卖萌"), x1 - half // 2 - 1, cy, half)
        return art
    if expr == "blink":
        d = ImageDraw.Draw(art)
        col = (52, 42, 64, 255)
        ymid = cy + 1
        for side in (-1, 1):
            ex = cx + side * int(bw * 0.24)
            half = max(4, int(bw * 0.18))
            d.line((ex - half, ymid - 1, ex + half, ymid - 1), fill=col, width=2)
            d.line((ex - half + 1, ymid, ex + half - 1, ymid), fill=col, width=1)
        return art
    return base


def run():
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for name, kind in SKINS:
        for expr in EXPRS:
            make(name, kind, expr).save(os.path.join(OUT, "%s_%s.png" % (name, expr)))
            n += 1
    print("expr frames:", n)


if __name__ == "__main__":
    run()
