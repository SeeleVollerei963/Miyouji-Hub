# -*- coding: utf-8 -*-
"""像素小人 v4：64x80，严格 15 色（4bpp 上限：索引 0 透明 + 15 色），参考用户给的像素风。

配色策略（每套皮肤只用这 15 个槽位，避免被量化器吃掉层次）：
  OUT / hair_sh / hair_mid / hair_hi / skin_sh / skin_mid / skin_hi
  dress_sh / dress_mid / dress_hi / accent / accent_dk / eye_dk / eye_mid / gold_hi
靴子=hair_sh、金边=accent、腮红=skin_sh、眼白=dress_hi。
"""

from PIL import Image, ImageDraw, ImageFilter

W, H = 64, 80

PAL = {
    "yusheng": dict(
        OUT=(42, 35, 52), hair_sh=(52, 45, 66), hair_mid=(76, 66, 88), hair_hi=(104, 92, 124),
        skin_sh=(226, 176, 160), skin_mid=(250, 214, 193), skin_hi=(255, 240, 231),
        dress_sh=(178, 186, 212), dress_mid=(224, 229, 243), dress_hi=(255, 255, 255),
        accent=(140, 186, 255), accent_dk=(96, 138, 206), eye_dk=(50, 72, 152), eye_mid=(96, 128, 226),
        gold_hi=(244, 220, 140),
    ),
    "bishi": dict(
        OUT=(46, 44, 62), hair_sh=(196, 204, 232), hair_mid=(224, 230, 248), hair_hi=(248, 250, 255),
        skin_sh=(226, 176, 160), skin_mid=(250, 214, 193), skin_hi=(255, 240, 231),
        dress_sh=(172, 184, 218), dress_mid=(220, 228, 246), dress_hi=(255, 255, 255),
        accent=(160, 194, 255), accent_dk=(108, 146, 210), eye_dk=(38, 90, 146), eye_mid=(92, 170, 216),
        gold_hi=(244, 220, 140),
    ),
    "sizhi": dict(
        OUT=(34, 26, 34), hair_sh=(36, 29, 38), hair_mid=(52, 41, 52), hair_hi=(74, 57, 72),
        skin_sh=(226, 176, 160), skin_mid=(250, 214, 193), skin_hi=(255, 240, 231),
        dress_sh=(64, 36, 44), dress_mid=(92, 50, 58), dress_hi=(124, 72, 80),
        accent=(255, 76, 108), accent_dk=(196, 40, 72), eye_dk=(146, 20, 44), eye_mid=(230, 58, 84),
        gold_hi=(240, 200, 120),
    ),
    "sisheng": dict(
        OUT=(38, 42, 60), hair_sh=(42, 48, 70), hair_mid=(62, 70, 98), hair_hi=(92, 102, 134),
        skin_sh=(226, 176, 160), skin_mid=(250, 214, 193), skin_hi=(255, 240, 231),
        dress_sh=(40, 48, 74), dress_mid=(60, 70, 102), dress_hi=(94, 106, 142),
        accent=(224, 230, 255), accent_dk=(146, 160, 212), eye_dk=(36, 68, 136), eye_mid=(84, 130, 214),
        gold_hi=(244, 220, 140),
    ),
    "elysia": dict(
        OUT=(56, 38, 52), hair_sh=(226, 150, 184), hair_mid=(246, 184, 210), hair_hi=(255, 220, 236),
        skin_sh=(226, 176, 160), skin_mid=(250, 214, 193), skin_hi=(255, 240, 231),
        dress_sh=(206, 190, 210), dress_mid=(242, 234, 244), dress_hi=(255, 255, 255),
        accent=(255, 152, 194), accent_dk=(212, 96, 146), eye_dk=(92, 104, 196), eye_mid=(138, 152, 240),
        gold_hi=(250, 228, 152),
    ),
}


def _outline(img, out):
    a = img.split()[3]
    grow = a.filter(ImageFilter.MaxFilter(3))
    px, ga, aa = img.load(), grow.load(), a.load()
    for y in range(H):
        for x in range(W):
            if ga[x, y] > 0 and aa[x, y] == 0:
                px[x, y] = out + (255,)
    return img


def body(d, p, cy, arm_up):
    # 颈
    d.rectangle((30, 39 + cy, 34, 43 + cy), fill=p["skin_sh"])
    # 腿
    for x in (27, 34):
        d.rectangle((x, 66 + cy, x + 3, 73 + cy), fill=p["skin_mid"])
        d.rectangle((x, 66 + cy, x, 73 + cy), fill=p["skin_sh"])
    # 靴
    d.rectangle((26, 73 + cy, 31, 79 + cy), fill=p["hair_sh"])
    d.rectangle((33, 73 + cy, 38, 79 + cy), fill=p["hair_sh"])
    d.rectangle((26, 73 + cy, 31, 74 + cy), fill=p["hair_mid"])
    d.rectangle((33, 73 + cy, 38, 74 + cy), fill=p["hair_mid"])
    # 裙
    d.polygon([(25, 43 + cy), (39, 43 + cy), (44, 50 + cy), (48, 66 + cy), (16, 66 + cy), (20, 50 + cy)],
              fill=p["dress_mid"])
    d.polygon([(25, 43 + cy), (30, 43 + cy), (28, 50 + cy), (26, 66 + cy), (20, 66 + cy), (22, 50 + cy)],
              fill=p["dress_hi"])
    d.polygon([(39, 43 + cy), (44, 50 + cy), (48, 66 + cy), (38, 66 + cy), (36, 50 + cy), (36, 43 + cy)],
              fill=p["dress_sh"])
    d.rectangle((20, 49 + cy, 44, 50 + cy), fill=p["dress_sh"])
    d.rectangle((16, 64 + cy, 48, 66 + cy), fill=p["accent"])
    # 胸口缎带
    d.rectangle((29, 42 + cy, 35, 43 + cy), fill=p["accent"])
    d.rectangle((31, 44 + cy, 33, 45 + cy), fill=p["accent_dk"])
    d.rectangle((28, 44 + cy, 30, 45 + cy), fill=p["accent"])
    d.rectangle((34, 44 + cy, 36, 45 + cy), fill=p["accent"])
    # 袖子
    d.ellipse((17, 45 + cy, 25, 53 + cy), fill=p["dress_hi"])
    d.ellipse((39, 45 + cy, 47, 53 + cy), fill=p["dress_hi"])
    d.ellipse((17, 50 + cy, 25, 53 + cy), fill=p["dress_sh"])
    d.ellipse((39, 50 + cy, 47, 53 + cy), fill=p["dress_sh"])


def arms(d, p, cy, arm_up):
    if arm_up:
        d.rectangle((19, 50 + cy, 22, 59 + cy), fill=p["skin_mid"])
        d.rectangle((44, 40 + cy, 46, 50 + cy), fill=p["skin_mid"])
        d.rectangle((43, 35 + cy, 48, 41 + cy), fill=p["skin_mid"])
        d.rectangle((44, 36 + cy, 46, 37 + cy), fill=p["skin_sh"])
        return
    d.rectangle((21, 49 + cy, 23, 58 + cy), fill=p["skin_mid"])
    d.rectangle((41, 49 + cy, 43, 58 + cy), fill=p["skin_mid"])
    d.rectangle((20, 57 + cy, 24, 60 + cy), fill=p["skin_mid"])
    d.rectangle((40, 57 + cy, 44, 60 + cy), fill=p["skin_mid"])
    d.rectangle((20, 59 + cy, 24, 60 + cy), fill=p["skin_sh"])
    d.rectangle((40, 59 + cy, 44, 60 + cy), fill=p["skin_sh"])


def head(d, p, key, cy):
    # 后发
    if key == "elysia":
        d.ellipse((16, 9 + cy, 48, 43 + cy), fill=p["hair_mid"])
        d.rectangle((16, 26 + cy, 19, 48 + cy), fill=p["hair_mid"])
        d.rectangle((44, 26 + cy, 47, 48 + cy), fill=p["hair_mid"])
        d.rectangle((16, 43 + cy, 19, 48 + cy), fill=p["hair_sh"])
        d.rectangle((44, 43 + cy, 47, 48 + cy), fill=p["hair_sh"])
        # 头顶双环
        for cx in (18, 34):
            d.arc((cx, 1 + cy, cx + 12, 15 + cy), 0, 360, fill=p["hair_hi"], width=3)
            d.arc((cx + 1, 2 + cy, cx + 11, 14 + cy), 0, 360, fill=p["accent"], width=1)
    else:
        d.ellipse((17, 10 + cy, 47, 42 + cy), fill=p["hair_mid"])
        d.rectangle((17, 26 + cy, 20, 46 + cy), fill=p["hair_mid"])
        d.rectangle((43, 26 + cy, 46, 46 + cy), fill=p["hair_mid"])
        d.rectangle((17, 42 + cy, 20, 46 + cy), fill=p["hair_sh"])
        d.rectangle((43, 42 + cy, 46, 46 + cy), fill=p["hair_sh"])
    d.arc((20, 10 + cy, 44, 36 + cy), 205, 295, fill=p["hair_hi"], width=2)
    # 脸
    d.ellipse((21, 15 + cy, 43, 40 + cy), fill=p["skin_mid"])
    d.ellipse((25, 17 + cy, 39, 22 + cy), fill=p["skin_hi"])
    d.rectangle((25, 39 + cy, 39, 40 + cy), fill=p["skin_sh"])
    # 刘海
    d.rectangle((21, 12 + cy, 43, 20 + cy), fill=p["hair_mid"])
    d.polygon([(21, 20 + cy), (25, 24 + cy), (24, 20 + cy)], fill=p["hair_mid"])
    d.polygon([(43, 20 + cy), (39, 24 + cy), (40, 20 + cy)], fill=p["hair_mid"])
    d.polygon([(24, 20 + cy), (26, 20 + cy), (25, 22 + cy)], fill=p["hair_sh"])
    d.polygon([(38, 20 + cy), (40, 20 + cy), (39, 22 + cy)], fill=p["hair_sh"])
    d.arc((21, 10 + cy, 43, 28 + cy), 195, 345, fill=p["hair_hi"], width=2)
    # 发饰
    if key in ("yusheng", "sisheng"):
        d.polygon([(44, 8 + cy), (53, 4 + cy), (51, 15 + cy)], fill=p["gold_hi"])
        d.polygon([(46, 9 + cy), (50, 7 + cy), (49, 12 + cy)], fill=p["accent"])
    elif key == "sizhi":
        d.ellipse((43, 5 + cy, 53, 15 + cy), fill=p["accent"])
        d.ellipse((45, 7 + cy, 51, 13 + cy), fill=p["accent_dk"])
        d.rectangle((47, 9 + cy, 49, 11 + cy), fill=p["gold_hi"])
    elif key == "bishi":
        d.ellipse((43, 5 + cy, 53, 15 + cy), fill=p["accent"])
        d.rectangle((46, 12 + cy, 50, 18 + cy), fill=p["accent_dk"])
    else:
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            d.ellipse((46 + dx, 8 + cy + dy, 50 + dx, 12 + cy + dy), fill=p["dress_hi"])
        d.rectangle((47, 9 + cy, 49, 11 + cy), fill=p["gold_hi"])


def face(d, p, cy, expr):
    ey = 25 + cy
    if expr in ("blink", "sleepy"):
        d.line((25, ey + 4, 32, ey + 4), fill=p["OUT"], width=2)
        d.line((33, ey + 4, 40, ey + 4), fill=p["OUT"], width=2)
    elif expr == "happy":
        d.arc((24, ey + 1, 32, ey + 8), 200, 340, fill=p["OUT"], width=2)
        d.arc((33, ey + 1, 41, ey + 8), 200, 340, fill=p["OUT"], width=2)
    else:
        for x0 in (24, 33):
            # 白眼球 7x6
            d.rectangle((x0, ey, x0 + 6, ey + 5), fill=p["dress_hi"])
            # 上睫毛 1px
            d.rectangle((x0, ey, x0 + 6, ey), fill=p["OUT"])
            d.rectangle((x0 - 1, ey, x0 - 1, ey + 1), fill=p["OUT"])
            # 虹膜 4x4，居中偏下
            d.rectangle((x0 + 2, ey + 1, x0 + 5, ey + 4), fill=p["eye_mid"])
            d.rectangle((x0 + 3, ey + 3, x0 + 5, ey + 4), fill=p["eye_dk"])
            # 高光
            d.rectangle((x0 + 2, ey + 1, x0 + 3, ey + 2), fill=p["dress_hi"])
    # 腮红
    d.rectangle((23, ey + 7, 25, ey + 7), fill=p["skin_sh"])
    d.rectangle((42, ey + 7, 44, ey + 7), fill=p["skin_sh"])
    # 嘴（眼下 2px）
    if expr in ("happy", "listen"):
        d.rectangle((31, ey + 8, 33, ey + 10), fill=p["accent_dk"])
        d.rectangle((31, ey + 9, 33, ey + 10), fill=p["hair_sh"])
    elif expr == "think":
        d.line((31, ey + 9, 34, ey + 9), fill=p["hair_sh"])
    else:
        d.rectangle((31, ey + 9, 33, ey + 9), fill=p["hair_sh"])


def sprite(key, expr="idle", frame=0):
    p = PAL[key]
    bob = 1 if frame else 0
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    body(d, p, bob, expr == "wave")
    head(d, p, key, bob)
    arms(d, p, bob, expr == "wave")
    face(d, p, bob, expr)
    if expr == "happy":
        for sx, sy in ((11, 12), (53, 18), (52, 36)):
            d.line((sx, sy - 2, sx, sy + 2), fill=p["gold_hi"])
            d.line((sx - 2, sy, sx + 2, sy), fill=p["gold_hi"])
    return _outline(img, p["OUT"])


def sheet(path, keys=("yusheng", "elysia"), exprs=("idle", "blink", "happy", "wave"), scale=4):
    img = Image.new("RGB", (len(exprs) * W * scale, len(keys) * H * scale), (18, 16, 26))
    for r, k in enumerate(keys):
        for c, e in enumerate(exprs):
            s = sprite(k, e, 0).resize((W * scale, H * scale), Image.NEAREST)
            img.paste(s, (c * W * scale, r * H * scale), s)
    img.save(path)
    print("saved", path, img.size)


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else r"..\assets\pixel\v4-preview.png"
    sheet(out)
