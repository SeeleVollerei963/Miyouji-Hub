# -*- coding: utf-8 -*-
"""表情帧：用模型自带的眼睛/眉毛/嘴巴部件拼表情。

希儿（4 套）
  happy  = 卖萌_眼睛（><）
  blink  = 闭眼线
  think  = 疑惑_眉毛 + 疑惑_嘴巴      （疑问）
  listen = 认真_眉毛 + 微笑_嘴巴      （认真）
  sleepy = 闭眼线 + 微笑_嘴巴         （困）
爱莉希雅（6 套，模型只有 L/R 闭眼件）
  以上都用同风格笔画：
  happy  = ^ ^       blink/sleepy = 闭眼横线
  think  = 一高一低眉 + 小圆嘴        listen = 平眉 + 短横嘴
"""

import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
SPR = os.path.join(ROOT, "assets", "pixel", "spine128")
PARTS = os.path.join(ROOT, "assets", "spine", "parts")
OUT = os.path.join(ROOT, "assets", "pixel", "spine128_expr")
ANCH = json.load(open(os.path.join(ROOT, "assets", "pixel", "anchors.json"), encoding="utf-8"))

SKINS = [("seele_01", "seele"), ("seele_02", "seele"), ("seele_03", "seele"), ("seele_04", "seele"),
         ("elysia_01", "elysia"), ("elysia_02", "elysia"), ("elysia_03", "elysia"),
         ("elysia_04", "elysia"), ("elysia_05", "elysia"), ("elysia_06", "elysia")]
EXPRS = ["idle", "blink", "happy", "think", "sleepy", "listen", "wave"]

DARK = (58, 44, 74, 255)
PINK = (70, 26, 52, 255)


def part(kind, name):
    p = os.path.join(PARTS, kind, name + ".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def erase(art, box, r=2.0):
    x0, y0, x1, y1 = [int(v) for v in box]
    bx = (max(0, x0 - 2), max(0, y0 - 2), min(art.width, x1 + 2), min(art.height, y1 + 2))
    patch = art.crop(bx).filter(ImageFilter.GaussianBlur(r))
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, patch.width - 1, patch.height - 1), fill=235)
    art.paste(patch, (bx[0], bx[1]), mask)


def paste(art, img, box):
    if img is None:
        return
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = max(1, x1 - x0 + 1), max(1, y1 - y0 + 1)
    im = img.resize((w, h), Image.LANCZOS)
    art.paste(im, (x0, y0), im)


def skin_above(art, box):
    a = np.asarray(art).astype(int)
    x0, y0, x1, y1 = [int(v) for v in box]
    reg = a[max(0, y1 + 1):y1 + 6, x0:x1 + 1]
    m = reg[..., 3] > 200
    if m.sum() < 4:
        return (250, 236, 226, 255)
    c = np.median(reg[m][:, :3], axis=0).astype(int)
    return (int(c[0]), int(c[1]), int(c[2]), 255)


def narrow(art, box, rows, color):
    """眼睑下压：保留眼睛下半部，把上半部换成肤色，再补一条上睫毛。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0 + 1, y1 - y0 + 1
    sc = skin_above(art, (x0, y0, x1, y1))
    reg = art.crop((x0, y0, x0 + w, y0 + h))
    keep = reg.crop((0, rows, w, h))
    art.paste(keep, (x0, y0))
    d = ImageDraw.Draw(art)
    d.rectangle((x0, y0 + h - rows, x1, y1), fill=sc)
    d.line((x0, y0 + h - rows, x1, y0 + h - rows), fill=color, width=2)


def boxes(a):
    x0, y0, x1, y1 = a["eye"]
    mx, my = a["mouth"]
    span = x1 - x0 + 1
    cx = (x0 + x1) // 2
    brow = (cx - span // 3, y0 - 5, cx + span // 3, y0 - 2)
    mouth = (cx - 3, my - 2, cx + 3, my + 3)
    return (x0, y0, x1, y1), brow, mouth, cx, my


def make(name, kind, expr):
    base = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA")
    if expr in ("idle", "wave"):
        return base
    a = ANCH[name]
    eye, brow, mouth, mx, my = boxes(a)
    x0, y0, x1, y1 = eye
    mid = (x0 + x1) // 2
    art = base.copy()
    d = ImageDraw.Draw(art)
    hw = max(4, (x1 - x0) // 6)

    def eye_c(cy, color, w=4):
        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.line((cx - hw, cy, cx + hw, cy), fill=color, width=w)

    def eye_arc(color, w=4):
        cy = (y0 + y1) // 2
        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.arc((cx - hw, cy - 3, cx + hw, cy + 5), 200, 340, fill=color, width=w)

    if kind == "seele":
        if expr == "happy":
            erase(art, eye)
            paste(art, part("seele", "卖萌_眼睛"), (x0, y0 - 1, x1, y1 + 1))
        elif expr == "blink":
            erase(art, eye, 1.6)
            eye_c((y0 + y1) // 2 + 1, DARK)
        elif expr == "think":
            erase(art, mouth, 1.6)
            # 一只眼半闭（疑问感），刘海遮眉毛所以不用眉毛
            lx = x0 + (mid - x0) // 2
            d.line((lx - hw, y0 + 3, lx + hw, y0 + 3), fill=DARK, width=2)
            paste(art, part("seele", "疑惑_嘴巴"), (mx - 3, my - 2, mx + 3, my + 2))
        elif expr == "listen":
            erase(art, mouth, 1.6)
            # 双眼上眼睑压低一点（专注感）
            for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
                d.line((cx - hw, y0 + 3, cx + hw, y0 + 3), fill=DARK, width=2)
            paste(art, part("seele", "微笑_嘴巴"), (mx - 5, my - 1, mx + 5, my + 2))
        elif expr == "sleepy":
            erase(art, eye, 1.6)
            eye_c((y0 + y1) // 2 + 2, DARK, 3)
            erase(art, mouth, 1.4)
            d.line((mx - 3, my, mx + 3, my), fill=DARK, width=2)
        return art

    # 爱莉希雅
    if expr == "happy":
        erase(art, eye, 1.6)
        eye_arc(PINK)
    elif expr in ("blink", "sleepy"):
        erase(art, eye, 1.6)
        eye_c((y0 + y1) // 2 + (2 if expr == "sleepy" else 1), PINK, 4)
        if expr == "sleepy":
            erase(art, mouth, 1.4)
            d.line((mx - 3, my, mx + 3, my), fill=PINK, width=2)
    elif expr == "think":
        erase(art, mouth, 1.6)
        lx = x0 + (mid - x0) // 2
        d.line((lx - hw, y0 + 3, lx + hw, y0 + 3), fill=PINK, width=2)
        d.ellipse((mx - 3, my - 3, mx + 3, my + 3), fill=(150, 70, 96, 255))
    elif expr == "listen":
        erase(art, mouth, 1.6)
        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.line((cx - hw, y0 + 3, cx + hw, y0 + 3), fill=PINK, width=2)
        d.line((mx - 4, my, mx + 4, my), fill=PINK, width=2)
    return art


def run():
    os.makedirs(OUT, exist_ok=True)
    for name, kind in SKINS:
        for expr in EXPRS:
            make(name, kind, expr).save(os.path.join(OUT, "%s_%s.png" % (name, expr)))
    print("expr frames:", len(SKINS) * len(EXPRS))


if __name__ == "__main__":
    run()
