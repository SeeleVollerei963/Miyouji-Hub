# -*- coding: utf-8 -*-
"""像素小人 + 动作帧：以 Spine 模型（希儿四套 / 爱莉希雅）为参考手绘 48x60 精灵，
   再按动作表生成多帧（呼吸、眨眼、笑、挥手、思考、睡着、听）。

输出 assets/pixel/anim/<key>/<action>_<i>.png（96x120，2 倍放大）
     assets/pixel/anim/sheet.png（全部角色 × 全部动作的对比图）
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import watch_v2_visuals as wv  # noqa: E402  (复用 PAL / chibi_v2)
import watch_mock as wm  # noqa: E402
import elysia_sprite as es  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "pixel", "anim")
W, H = 48, 60

INK = wv.INK
SKIN = wv.SKIN
SKIN_SH = wv.SKIN_SH
BLUSH = wv.BLUSH

# 爱莉希雅：粉发 + 蓝紫眼 + 白裙粉饰（取自模型封面取色）
ELY = {
    "hair": (241, 198, 229),
    "hi": (255, 226, 243),
    "eye": (128, 140, 226),
    "dress": (252, 246, 248),
    "dress2": (250, 226, 236),
    "acc": (255, 138, 186),
    "dark": (150, 106, 140),
}


def _rect(d, box, c):
    d.rectangle(box, fill=c)


def elysia(expr="idle", frame=0):
    """爱莉希雅：长发大波浪 + 白色头饰 + 粉色束腰连衣裙。"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hair, hi = ELY["hair"], ELY["hi"]
    dark = ELY["dark"]
    eye, eye_dark = ELY["eye"], tuple(int(c * 0.55) for c in ELY["eye"])
    bob = frame % 2  # 呼吸：整体下移 1px

    # 长发（背后一大片波浪 + 两侧卷）
    d.ellipse((7, 2 + bob, 41, 40 + bob), fill=hair)
    d.polygon([(8, 26 + bob), (12, 52 + bob), (18, 54 + bob), (15, 34 + bob)], fill=hair)
    d.polygon([(40, 26 + bob), (36, 52 + bob), (30, 54 + bob), (33, 34 + bob)], fill=hair)
    d.polygon([(12, 40 + bob), (18, 42 + bob), (15, 50 + bob)], fill=dark)

    # 腿 + 短靴
    d.rectangle((21, 46 + bob, 23, 55 + bob), fill=SKIN)
    d.rectangle((25, 46 + bob, 27, 55 + bob), fill=SKIN)
    d.rectangle((19, 53 + bob, 23, 57 + bob), fill=(236, 120, 168))
    d.rectangle((25, 53 + bob, 29, 57 + bob), fill=(236, 120, 168))

    # 裙子：白色为主 + 粉色束腰 + 荷叶边
    d.polygon([(16, 32 + bob), (32, 32 + bob), (37, 47 + bob), (11, 47 + bob)], fill=ELY["dress"])
    d.rectangle((11, 45 + bob, 37, 47 + bob), fill=ELY["dress2"])
    d.polygon([(17, 31 + bob), (31, 31 + bob), (29, 37 + bob), (19, 37 + bob)], fill=ELY["acc"])
    d.rectangle((22, 34 + bob, 26, 35 + bob), fill=(255, 240, 250))

    # 手臂（挥手帧抬起来）
    if expr == "wave" and frame >= 1:
        d.rectangle((33, 22 + bob, 36, 30 + bob), fill=SKIN)  # 上举的手臂
        d.rectangle((33, 26 + bob, 36, 29 + bob), fill=SKIN_SH)
        d.ellipse((32, 18 + bob, 37, 23 + bob), fill=SKIN)    # 手
        d.rectangle((12, 33 + bob, 15, 42 + bob), fill=SKIN)
    else:
        d.rectangle((12, 33 + bob, 15, 42 + bob), fill=SKIN)
        d.rectangle((33, 33 + bob, 36, 42 + bob), fill=SKIN)

    # 头
    d.ellipse((13, 5 + bob, 35, 35 + bob), fill=SKIN)

    # 刘海：大偏分 + 鬓角卷
    d.polygon([(13, 6 + bob), (35, 6 + bob), (38, 18 + bob), (33, 14 + bob), (29, 20 + bob),
               (25, 15 + bob), (20, 20 + bob), (16, 14 + bob), (10, 18 + bob)], fill=hair)
    d.rectangle((11, 12 + bob, 15, 30 + bob), fill=hair)
    d.rectangle((33, 12 + bob, 37, 32 + bob), fill=hair)
    d.ellipse((9, 24 + bob, 14, 32 + bob), fill=hair)
    d.ellipse((34, 26 + bob, 39, 34 + bob), fill=hair)
    d.line((18, 8 + bob, 25, 7 + bob), fill=hi, width=1)
    d.line((28, 7 + bob, 33, 10 + bob), fill=hi, width=1)

    # 头饰：白色花 + 粉缎带
    d.ellipse((30, 2 + bob, 38, 10 + bob), fill=(255, 253, 255))
    d.ellipse((33, 4 + bob, 36, 7 + bob), fill=ELY["acc"])
    d.polygon([(14, 4 + bob), (20, 1 + bob), (22, 5 + bob), (17, 7 + bob)], fill=ELY["acc"])

    draw_face(d, expr, eye, eye_dark, eye_off=bob)
    return im


def draw_face(d, expr, eye, eye_dark, eye_off=0):
    top = 22 + eye_off
    for ex in (16, 26):
        if expr == "blink":
            d.line((ex, top + 3, ex + 5, top + 3), fill=(52, 42, 62), width=1)
            continue
        if expr == "happy":
            d.arc((ex, top - 1, ex + 6, top + 7), 200, 340, fill=(52, 42, 62), width=1)
            continue
        h = 8 if expr != "sleepy" else 5
        t = top if expr != "sleepy" else top + 2
        d.rounded_rectangle((ex, t, ex + 5, t + h - 1), radius=2, fill=eye_dark)
        d.rounded_rectangle((ex, t + 1, ex + 5, t + h - 2), radius=2, fill=eye)
        if h > 5:
            d.rectangle((ex + 1, t + h - 3, ex + 4, t + h - 2),
                        fill=tuple(min(255, int(c * 1.4)) for c in eye))
        d.rectangle((ex + 1, t + 1, ex + 2, t + 2), fill=(255, 255, 255))
        d.line((ex, t, ex + 5, t), fill=(46, 38, 58), width=1)
    if expr != "sleepy":
        d.ellipse((13, 28 + eye_off, 17, 31 + eye_off), fill=BLUSH)
        d.ellipse((31, 28 + eye_off, 35, 31 + eye_off), fill=BLUSH)
    if expr == "happy":
        d.ellipse((23, 30 + eye_off, 25, 33 + eye_off), fill=(126, 52, 66))
        d.rectangle((23, 29 + eye_off, 25, 29 + eye_off), fill=(240, 170, 180))
    elif expr == "listen":
        d.ellipse((23, 30 + eye_off, 25, 32 + eye_off), fill=(126, 52, 66))
    elif expr == "think":
        d.line((23, 31 + eye_off, 25, 31 + eye_off), fill=(126, 52, 66), width=1)
    else:
        d.line((23, 30 + eye_off, 25, 30 + eye_off), fill=(150, 96, 104), width=1)


def seele(key, expr="idle", frame=0):
    """复用 v2 的希儿精灵，叠加动作帧（呼吸下移 / 挥手抬臂 / 思考歪头）。"""
    im = wv.chibi_v2(key, expr if expr != "wave" else "idle", scale=1)
    d = ImageDraw.Draw(im)
    if expr == "idle":
        if frame % 2:
            im = Image.fromarray(_shift_down(im)).convert("RGBA")
    elif expr == "wave":
        d = ImageDraw.Draw(im)
        if frame >= 1:
            d.rectangle((12, 30, 15, 42), fill=SKIN)      # 左手垂下
            d.rectangle((33, 26, 36, 34), fill=SKIN)      # 右手上举
            d.ellipse((32, 22, 37, 27), fill=SKIN)
            d.rectangle((33, 30, 36, 33), fill=SKIN_SH)
            if frame == 2:                                # 手再抬高一格
                d.rectangle((32, 24, 37, 27), fill=SKIN)
                d.ellipse((31, 20, 36, 25), fill=SKIN)
    elif expr == "happy" and frame >= 1:
        im = Image.fromarray(_shift_up(im, frame)).convert("RGBA")
        d = ImageDraw.Draw(im)
        for (sx, sy) in ((8, 4), (38, 8)):
            d.line((sx, sy, sx + 2, sy), fill=(255, 246, 190), width=1)
            d.line((sx + 1, sy - 1, sx + 1, sy + 1), fill=(255, 246, 190), width=1)
    elif expr == "think" and frame % 2:
        im = Image.fromarray(_tilt(im)).convert("RGBA")
    return im


def _shift_down(im):
    import numpy as np

    a = np.asarray(im)
    out = np.zeros_like(a)
    out[1:] = a[:-1]
    return out


def _shift_up(im, n=1):
    import numpy as np

    a = np.asarray(im)
    out = np.zeros_like(a)
    out[:-n] = a[n:]
    return out


def _tilt(im):
    import numpy as np

    a = np.asarray(im)
    out = np.zeros_like(a)
    out[:, 1:] = a[:, :-1]          # 整体右移 1px，当作歪头
    return out


ACTIONS = [
    ("idle", 2, "呼吸"),
    ("blink", 1, "眨眼"),
    ("happy", 3, "开心"),
    ("wave", 3, "挥手"),
    ("think", 2, "思考"),
    ("sleepy", 2, "睡着"),
    ("listen", 2, "倾听"),
]

CHARS = [
    ("yusheng", "愈生佑翎", "seele"),
    ("bishi", "彼岸双生", "seele"),
    ("sizhi", "死之律者", "seele"),
    ("sisheng", "死生之律者", "seele"),
    ("elysia", "爱莉希雅", "ely"),
]


def build():
    os.makedirs(OUT, exist_ok=True)
    frames = {}
    for key, cn, kind in CHARS:
        d = os.path.join(OUT, key)
        os.makedirs(d, exist_ok=True)
        for act, n, _cn in ACTIONS:
            for i in range(n):
                img = es.elysia(act, i) if kind == "ely" else seele(key, act, i)
                img.resize((W * 2, H * 2), Image.NEAREST).save(
                    os.path.join(d, "%s_%d.png" % (act, i))
                )
                frames[(key, act, i)] = img
    return frames


def sheet(frames):
    sc = 2
    cw, ch = W * sc, H * sc
    pad, gap, head, label_w = 14, 8, 82, 108
    groups = [(act, n, cn) for act, n, cn in ACTIONS]
    sw = pad * 2 + label_w + sum(n * (cw + gap) + 10 for _a, n, _c in groups)
    sh = head + len(CHARS) * (ch + 24) + pad
    img = Image.new("RGB", (sw, sh), (10, 9, 16))
    d = ImageDraw.Draw(img)
    f = wv.wm.font(15, False)
    fb = wv.wm.font(17, True)
    d.text((pad, 12), "像素小人 · 动作帧表（按 Spine 模型重绘）", font=fb, fill=(238, 236, 250))
    d.text((pad, 40), "呼吸 2 帧 / 眨眼 1 帧 / 开心 3 帧 / 挥手 3 帧 / 思考 2 帧 / 睡着 2 帧 / 倾听 2 帧",
           font=f, fill=(150, 148, 176))

    x = pad + label_w
    for act, n, cn in groups:
        d.text((x + 2, 60), cn, font=f, fill=(120, 190, 255))
        x += n * (cw + gap) + 10

    y = head
    for key, cn, _kind in CHARS:
        d.text((pad, y + ch // 2 - 8), cn, font=f, fill=(212, 208, 238))
        x = pad + label_w
        for act, n, _c in groups:
            for i in range(n):
                im = frames[(key, act, i)].resize((cw, ch), Image.NEAREST)
                img.paste(im, (x, y), im)
                x += cw + gap
            x += 10
        y += ch + 24
    p = os.path.join(OUT, "sheet.png")
    img.save(p)
    print("saved", p, img.size)


def gif(frames):
    outs = []
    for key, cn, _k in CHARS:
        seq = []
        for act, n, _c in ACTIONS:
            for i in range(n):
                seq.append(frames[(key, act, i)].resize((W * 3, H * 3), Image.NEAREST))
        p = os.path.join(OUT, key + ".gif")
        seq[0].save(p, save_all=True, append_images=seq[1:], duration=380, loop=0)
        outs.append(p)
    print("gif:", ", ".join(os.path.basename(o) for o in outs))


if __name__ == "__main__":
    fr = build()
    sheet(fr)
    gif(fr)
