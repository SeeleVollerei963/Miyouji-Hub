# -*- coding: utf-8 -*-
"""爱莉希雅：粉色长卷发 + 白色头饰 + 白/粉连衣裙（48x60 版式，和希儿同一骨架比例）。"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_v2_visuals as wv  # noqa: E402

W, H = 48, 60
SKIN = wv.SKIN
SKIN_SH = wv.SKIN_SH
BLUSH = wv.BLUSH

HAIR = (241, 198, 229)
HAIR_HI = (255, 228, 244)
HAIR_DK = (198, 138, 178)
EYE = (124, 138, 226)
EYE_DK = (62, 70, 150)
DRESS = (252, 246, 250)
DRESS_SH = (232, 216, 236)
RIBBON = (255, 128, 180)
RIBBON_DK = (214, 86, 140)
BOOT = (238, 122, 170)


def elysia(expr="idle", frame=0):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bob = frame % 2 if expr in ("idle", "think", "listen", "blink") else 0

    # --- 后发：只到肩，别盖住身子 ---
    d.ellipse((10, 2 + bob, 38, 34 + bob), fill=HAIR)
    # 两侧长卷（细一点）
    d.polygon([(10, 22 + bob), (14, 26 + bob), (13, 46 + bob), (9, 42 + bob)], fill=HAIR)
    d.polygon([(38, 22 + bob), (34, 26 + bob), (35, 46 + bob), (39, 42 + bob)], fill=HAIR)
    d.ellipse((8, 42 + bob, 15, 50 + bob), fill=HAIR)
    d.ellipse((33, 42 + bob, 40, 50 + bob), fill=HAIR)
    d.polygon([(11, 30 + bob), (14, 34 + bob), (12, 44 + bob)], fill=HAIR_DK)

    # --- 腿 + 靴 ---
    d.rectangle((21, 46 + bob, 23, 54 + bob), fill=SKIN)
    d.rectangle((25, 46 + bob, 27, 54 + bob), fill=SKIN)
    d.rectangle((20, 52 + bob, 23, 56 + bob), fill=BOOT)
    d.rectangle((25, 52 + bob, 28, 56 + bob), fill=BOOT)
    d.rectangle((20, 52 + bob, 23, 53 + bob), fill=(255, 168, 200))

    # --- 裙：白底 + 粉束腰 + 荷叶边 ---
    d.polygon([(17, 33 + bob), (31, 33 + bob), (37, 48 + bob), (11, 48 + bob)], fill=DRESS)
    d.rectangle((11, 46 + bob, 37, 48 + bob), fill=DRESS_SH)
    d.polygon([(18, 32 + bob), (30, 32 + bob), (29, 38 + bob), (19, 38 + bob)], fill=RIBBON)
    d.rectangle((23, 35 + bob, 25, 36 + bob), fill=(255, 244, 250))
    # 裙上粉色花纹
    for x in (15, 21, 27, 33):
        d.rectangle((x, 41 + bob, x + 1, 42 + bob), fill=(255, 196, 220))

    # --- 手臂（挥手时右臂抬起） ---
    if expr == "wave" and frame >= 1:
        d.rectangle((12, 33 + bob, 15, 42 + bob), fill=SKIN)
        d.rectangle((12, 40 + bob, 15, 42 + bob), fill=SKIN_SH)
        arm_y = 22 if frame == 1 else 19
        d.rectangle((34, arm_y + bob, 37, 31 + bob), fill=SKIN)
        d.ellipse((33, arm_y - 4 + bob, 38, arm_y + 1 + bob), fill=SKIN)
        d.rectangle((33, 26 + bob, 37, 29 + bob), fill=(255, 246, 250))  # 袖口
    else:
        d.rectangle((12, 33 + bob, 15, 42 + bob), fill=SKIN)
        d.rectangle((33, 33 + bob, 36, 42 + bob), fill=SKIN)
        d.rectangle((12, 40 + bob, 15, 42 + bob), fill=SKIN_SH)
        d.rectangle((33, 40 + bob, 36, 42 + bob), fill=SKIN_SH)

    # --- 头 ---
    d.ellipse((13, 6 + bob, 35, 35 + bob), fill=SKIN)
    d.rectangle((22, 31 + bob, 26, 34 + bob), fill=SKIN_SH)

    # --- 刘海：大偏分 + 两侧鬓发 ---
    d.polygon([(13, 7 + bob), (35, 7 + bob), (38, 19 + bob), (33, 15 + bob), (29, 21 + bob),
               (25, 16 + bob), (20, 21 + bob), (16, 15 + bob), (10, 19 + bob)], fill=HAIR)
    d.rectangle((11, 13 + bob, 15, 30 + bob), fill=HAIR)
    d.rectangle((33, 13 + bob, 37, 32 + bob), fill=HAIR)
    d.ellipse((9, 25 + bob, 14, 33 + bob), fill=HAIR)
    d.ellipse((34, 27 + bob, 39, 35 + bob), fill=HAIR)
    d.line((18, 9 + bob, 25, 8 + bob), fill=HAIR_HI, width=1)
    d.line((28, 8 + bob, 33, 11 + bob), fill=HAIR_HI, width=1)
    d.rectangle((11, 26 + bob, 12, 33 + bob), fill=HAIR_HI)

    # --- 头饰：白花 + 粉缎带 ---
    d.ellipse((29, 1 + bob, 37, 9 + bob), fill=(255, 253, 255))
    d.ellipse((32, 3 + bob, 35, 6 + bob), fill=RIBBON)
    d.polygon([(13, 5 + bob), (19, 2 + bob), (21, 6 + bob), (16, 8 + bob)], fill=RIBBON)
    d.polygon([(14, 6 + bob), (18, 7 + bob), (16, 4 + bob)], fill=RIBBON_DK)

    # --- 表情 ---
    off = bob
    top = 22 + off
    for ex in (16, 26):
        if expr == "blink":
            d.line((ex, top + 3, ex + 5, top + 3), fill=(60, 48, 70), width=1)
            continue
        if expr == "happy":
            d.arc((ex, top - 2, ex + 6, top + 6), 200, 340, fill=(60, 48, 70), width=1)
            continue
        h = 8 if expr != "sleepy" else 5
        t = top if expr != "sleepy" else top + 2
        d.rounded_rectangle((ex, t, ex + 5, t + h - 1), radius=2, fill=EYE_DK)
        d.rounded_rectangle((ex, t + 1, ex + 5, t + h - 2), radius=2, fill=EYE)
        d.rectangle((ex + 1, t + 1, ex + 2, t + 2), fill=(255, 255, 255))
        d.line((ex, t, ex + 5, t), fill=(58, 46, 68), width=1)

    if expr != "sleepy":
        d.ellipse((13, 27 + off, 17, 30 + off), fill=BLUSH)
        d.ellipse((31, 27 + off, 35, 30 + off), fill=BLUSH)
    if expr == "happy":
        d.ellipse((23, 29 + off, 25, 32 + off), fill=(150, 66, 84))
    elif expr == "listen":
        d.ellipse((23, 29 + off, 25, 31 + off), fill=(150, 66, 84))
    elif expr == "think":
        d.line((23, 30 + off, 25, 30 + off), fill=(150, 66, 84), width=1)
    else:
        d.line((23, 29 + off, 25, 29 + off), fill=(170, 110, 120), width=1)
    return im


if __name__ == "__main__":
    import pixel_chibi as pc  # noqa: F401

    img = Image.new("RGBA", (W * 7, H), (0, 0, 0, 0))
    for i, (a, f) in enumerate([("idle", 0), ("idle", 1), ("blink", 0), ("happy", 0),
                                ("wave", 1), ("think", 1), ("listen", 0)]):
        img.alpha_composite(elysia(a, f), (i * W, 0))
    img.resize((W * 7 * 4, H * 4), Image.NEAREST).save(
        os.path.join(os.path.dirname(HERE), "assets", "pixel", "anim", "elysia-preview.png"))
    print("ok")
