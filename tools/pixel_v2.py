# -*- coding: utf-8 -*-
"""像素小人 v2：64x80，参考用户给的像素风（1px 描边、分层阴影、大眼、发饰）。

结构（自上而下）：
  发顶环/发饰 y 2..14 | 头 11..41 | 刘海 11..24 | 眼 26..32 | 嘴 34
  颈 39..42 | 裙 42..62 | 臂 46..58 | 腿 62..72 | 靴 72..78
"""

from PIL import Image, ImageDraw, ImageFilter

W, H = 64, 80
OUT = (44, 37, 54)

PAL = {
    "yusheng": dict(
        hair_sh=(56, 49, 70), hair_mid=(78, 68, 90), hair_hi=(104, 92, 122), hair_top=(132, 118, 156),
        skin_sh=(228, 178, 162), skin_mid=(250, 214, 193), skin_hi=(255, 240, 230),
        dress_sh=(184, 192, 216), dress_mid=(226, 231, 244), dress_hi=(255, 255, 255),
        accent=(146, 190, 255), accent_dk=(96, 140, 210), trim=(170, 198, 255),
        eye_dk=(52, 74, 156), eye_mid=(96, 128, 226), eye_hi=(196, 214, 255),
        gold=(200, 162, 76), gold_hi=(244, 220, 140),
        boot=(72, 64, 86), boot_hi=(104, 94, 126), blush=(246, 186, 192),
    ),
    "bishi": dict(
        hair_sh=(198, 206, 232), hair_mid=(224, 230, 248), hair_hi=(243, 246, 255), hair_top=(255, 255, 255),
        skin_sh=(228, 178, 162), skin_mid=(250, 214, 193), skin_hi=(255, 240, 230),
        dress_sh=(178, 190, 222), dress_mid=(222, 230, 246), dress_hi=(255, 255, 255),
        accent=(164, 196, 255), accent_dk=(112, 150, 212), trim=(140, 172, 224),
        eye_dk=(40, 92, 148), eye_mid=(92, 170, 216), eye_hi=(198, 234, 255),
        gold=(200, 162, 76), gold_hi=(244, 220, 140),
        boot=(146, 156, 186), boot_hi=(188, 196, 220), blush=(246, 186, 192),
    ),
    "sizhi": dict(
        hair_sh=(34, 27, 36), hair_mid=(50, 39, 50), hair_hi=(72, 55, 70), hair_top=(96, 74, 92),
        skin_sh=(228, 178, 162), skin_mid=(250, 214, 193), skin_hi=(255, 240, 230),
        dress_sh=(66, 38, 46), dress_mid=(94, 52, 60), dress_hi=(124, 72, 80),
        accent=(255, 76, 108), accent_dk=(196, 40, 72), trim=(210, 62, 90),
        eye_dk=(146, 20, 44), eye_mid=(228, 58, 82), eye_hi=(255, 170, 182),
        gold=(164, 118, 58), gold_hi=(218, 174, 96),
        boot=(52, 32, 42), boot_hi=(82, 50, 62), blush=(226, 120, 128),
    ),
    "sisheng": dict(
        hair_sh=(44, 50, 72), hair_mid=(62, 70, 98), hair_hi=(90, 100, 130), hair_top=(124, 136, 172),
        skin_sh=(228, 178, 162), skin_mid=(250, 214, 193), skin_hi=(255, 240, 230),
        dress_sh=(42, 50, 76), dress_mid=(60, 70, 102), dress_hi=(90, 102, 138),
        accent=(226, 232, 255), accent_dk=(148, 162, 212), trim=(198, 208, 248),
        eye_dk=(38, 70, 138), eye_mid=(84, 130, 214), eye_hi=(196, 220, 255),
        gold=(200, 162, 76), gold_hi=(244, 220, 140),
        boot=(38, 44, 68), boot_hi=(64, 72, 102), blush=(246, 186, 192),
    ),
    "elysia": dict(
        hair_sh=(228, 152, 186), hair_mid=(246, 184, 210), hair_hi=(255, 216, 232), hair_top=(255, 244, 250),
        skin_sh=(228, 178, 162), skin_mid=(250, 214, 193), skin_hi=(255, 240, 230),
        dress_sh=(208, 192, 212), dress_mid=(242, 234, 244), dress_hi=(255, 255, 255),
        accent=(255, 152, 194), accent_dk=(212, 96, 146), trim=(255, 178, 210),
        eye_dk=(94, 106, 198), eye_mid=(138, 152, 240), eye_hi=(216, 226, 255),
        gold=(210, 174, 94), gold_hi=(250, 228, 152),
        boot=(212, 130, 168), boot_hi=(242, 176, 204), blush=(246, 170, 186),
    ),
}


def _outline(img):
    a = img.split()[3]
    grow = a.filter(ImageFilter.MaxFilter(3))
    px, ga, aa = img.load(), grow.load(), a.load()
    for y in range(H):
        for x in range(W):
            if ga[x, y] > 0 and aa[x, y] == 0:
                px[x, y] = OUT + (255,)
    return img


def _ornament(d, p, key, cy):
    if key in ("yusheng", "sisheng"):
        d.polygon([(44, 8 + cy), (54, 3 + cy), (51, 15 + cy)], fill=p["gold"])
        d.polygon([(46, 9 + cy), (51, 6 + cy), (49, 12 + cy)], fill=p["gold_hi"])
    elif key == "sizhi":
        d.ellipse((43, 5 + cy, 53, 15 + cy), fill=p["accent"])
        d.ellipse((45, 7 + cy, 51, 13 + cy), fill=p["accent_dk"])
        d.ellipse((47, 9 + cy, 49, 11 + cy), fill=p["gold_hi"])
    elif key == "bishi":
        d.ellipse((43, 5 + cy, 53, 15 + cy), fill=p["accent"])
        d.rectangle((46, 12 + cy, 50, 18 + cy), fill=p["accent_dk"])
    else:  # elysia：白花
        for (dx, dy) in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            d.ellipse((46 + dx, 8 + cy + dy, 50 + dx, 12 + cy + dy), fill=p["dress_hi"])
        d.ellipse((47, 9 + cy, 49, 11 + cy), fill=p["gold_hi"])


def _hair_back(d, p, key, cy):
    if key == "elysia":
        d.ellipse((14, 7 + cy, 50, 45 + cy), fill=p["hair_mid"])
        d.ellipse((11, 22 + cy, 20, 58 + cy), fill=p["hair_mid"])
        d.ellipse((44, 22 + cy, 53, 58 + cy), fill=p["hair_mid"])
        d.ellipse((11, 46 + cy, 20, 58 + cy), fill=p["hair_sh"])
        d.ellipse((44, 46 + cy, 53, 58 + cy), fill=p["hair_sh"])
        # 头顶双环（空心）
        for cx0 in (17, 35):
            d.arc((cx0, 2 + cy, cx0 + 12, 14 + cy), 0, 360, fill=p["hair_hi"], width=3)
            d.arc((cx0 + 1, 3 + cy, cx0 + 11, 13 + cy), 0, 360, fill=p["accent"], width=1)
    else:
        d.ellipse((15, 8 + cy, 49, 44 + cy), fill=p["hair_mid"])
        d.ellipse((13, 22 + cy, 21, 54 + cy), fill=p["hair_mid"])
        d.ellipse((43, 22 + cy, 51, 54 + cy), fill=p["hair_mid"])
        d.ellipse((13, 44 + cy, 21, 54 + cy), fill=p["hair_sh"])
        d.ellipse((43, 44 + cy, 51, 54 + cy), fill=p["hair_sh"])
    # 后发高光
    d.arc((16, 8 + cy, 48, 40 + cy), 195, 300, fill=p["hair_top"], width=2)


def _head(d, p, key, cy):
    _hair_back(d, p, key, cy)
    # 脸
    d.ellipse((21, 16 + cy, 43, 42 + cy), fill=p["skin_mid"])
    d.ellipse((22, 17 + cy, 42, 25 + cy), fill=p["skin_hi"])
    d.rectangle((22, 40 + cy, 42, 41 + cy), fill=p["skin_sh"])
    # 刘海：几缕尖发盖住额头
    d.rectangle((21, 13 + cy, 43, 21 + cy), fill=p["hair_mid"])
    d.polygon([(21, 21 + cy), (27, 28 + cy), (25, 17 + cy)], fill=p["hair_mid"])
    d.polygon([(43, 21 + cy), (37, 28 + cy), (39, 17 + cy)], fill=p["hair_mid"])
    d.polygon([(30, 21 + cy), (34, 21 + cy), (32, 27 + cy)], fill=p["hair_mid"])
    d.polygon([(24, 22 + cy), (27, 22 + cy), (25, 27 + cy)], fill=p["hair_sh"])
    d.polygon([(37, 22 + cy), (40, 22 + cy), (39, 27 + cy)], fill=p["hair_sh"])
    d.arc((20, 10 + cy, 44, 30 + cy), 190, 350, fill=p["hair_hi"], width=2)
    _ornament(d, p, key, cy)


def _face(d, p, cy, expr):
    ey = 25 + cy
    if expr in ("blink", "sleepy"):
        d.line((24, ey + 4, 30, ey + 4), fill=OUT, width=2)
        d.line((34, ey + 4, 40, ey + 4), fill=OUT, width=2)
        d.line((24, ey + 4, 30, ey + 4), fill=p["eye_dk"], width=1)
    elif expr == "happy":
        d.arc((23, ey, 31, ey + 8), 200, 340, fill=OUT, width=2)
        d.arc((33, ey, 41, ey + 8), 200, 340, fill=OUT, width=2)
    else:
        for x0 in (24, 34):
            d.rectangle((x0, ey, x0 + 6, ey + 7), fill=(255, 255, 255))
            d.rectangle((x0, ey, x0 + 6, ey), fill=OUT)
            d.rectangle((x0, ey + 1, x0 + 6, ey + 6), fill=p["eye_mid"])
            d.rectangle((x0 + 1, ey + 1, x0 + 3, ey + 2), fill=p["eye_hi"])
            d.rectangle((x0 + 4, ey + 4, x0 + 6, ey + 6), fill=p["eye_dk"])
            d.rectangle((x0 + 2, ey + 2, x0 + 3, ey + 3), fill=(255, 255, 255))
    d.rectangle((21, ey + 8, 24, ey + 9), fill=p["blush"])
    d.rectangle((40, ey + 8, 43, ey + 9), fill=p["blush"])
    if expr in ("happy", "listen"):
        d.rectangle((31, ey + 7, 33, ey + 9), fill=(196, 92, 100))
    elif expr == "think":
        d.line((31, ey + 8, 34, ey + 8), fill=(190, 112, 104))
    else:
        d.rectangle((31, ey + 8, 32, ey + 8), fill=(198, 108, 112))


def _body(d, p, skin, cy, arm_up):
    # 颈
    d.rectangle((30, 39 + cy, 34, 43 + cy), fill=p["skin_sh"])
    # 腿
    d.rectangle((27, 66 + cy, 30, 73 + cy), fill=p["skin_mid"])
    d.rectangle((34, 66 + cy, 37, 73 + cy), fill=p["skin_mid"])
    d.rectangle((27, 66 + cy, 28, 73 + cy), fill=p["skin_sh"])
    d.rectangle((34, 66 + cy, 35, 73 + cy), fill=p["skin_sh"])
    # 靴
    d.rectangle((26, 73 + cy, 31, 79 + cy), fill=p["boot"])
    d.rectangle((33, 73 + cy, 38, 79 + cy), fill=p["boot"])
    d.rectangle((26, 73 + cy, 31, 74 + cy), fill=p["boot_hi"])
    d.rectangle((33, 73 + cy, 38, 74 + cy), fill=p["boot_hi"])
    # 裙
    d.polygon([(23, 43 + cy), (41, 43 + cy), (46, 66 + cy), (18, 66 + cy)], fill=p["dress_mid"])
    d.polygon([(23, 43 + cy), (31, 43 + cy), (31, 66 + cy), (18, 66 + cy)], fill=p["dress_hi"])
    d.polygon([(41, 43 + cy), (46, 66 + cy), (37, 66 + cy), (36, 43 + cy)], fill=p["dress_sh"])
    d.rectangle((18, 64 + cy, 46, 66 + cy), fill=p["trim"])
    # 胸口缎带
    d.rectangle((28, 42 + cy, 36, 46 + cy), fill=p["accent"])
    d.rectangle((31, 43 + cy, 33, 45 + cy), fill=p["accent_dk"])
    d.rectangle((28, 46 + cy, 36, 47 + cy), fill=p["accent_dk"])
    # 袖子
    d.ellipse((15, 43 + cy, 25, 53 + cy), fill=p["dress_hi"])
    d.ellipse((39, 43 + cy, 49, 53 + cy), fill=p["dress_hi"])
    d.ellipse((15, 49 + cy, 25, 53 + cy), fill=p["dress_sh"])
    d.ellipse((39, 49 + cy, 49, 53 + cy), fill=p["dress_sh"])
    # 手臂 + 手
    if arm_up:
        d.rectangle((22, 52 + cy, 24, 58 + cy), fill=p["skin_mid"])
        d.rectangle((18, 56 + cy, 21, 59 + cy), fill=p["skin_mid"])
        d.rectangle((44, 40 + cy, 46, 50 + cy), fill=p["skin_mid"])
        d.rectangle((44, 36 + cy, 48, 40 + cy), fill=p["skin_mid"])
        d.rectangle((45, 37 + cy, 47, 38 + cy), fill=p["skin_sh"])
    else:
        d.rectangle((22, 50 + cy, 24, 58 + cy), fill=p["skin_mid"])
        d.rectangle((40, 50 + cy, 42, 58 + cy), fill=p["skin_mid"])
        d.rectangle((21, 57 + cy, 24, 60 + cy), fill=p["skin_mid"])
        d.rectangle((40, 57 + cy, 43, 60 + cy), fill=p["skin_mid"])
        d.rectangle((21, 59 + cy, 24, 60 + cy), fill=p["skin_sh"])
        d.rectangle((40, 59 + cy, 43, 60 + cy), fill=p["skin_sh"])


def sprite(key, expr="idle", frame=0):
    p = PAL[key]
    bob = 1 if frame else 0
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _body(d, p, key, bob, expr == "wave")
    _head(d, p, key, bob)
    _face(d, p, bob, expr)
    if expr == "happy":
        for (sx, sy) in ((11, 12), (53, 18), (52, 36)):
            d.line((sx, sy - 2, sx, sy + 2), fill=p["gold_hi"])
            d.line((sx - 2, sy, sx + 2, sy), fill=p["gold_hi"])
    if expr == "sleepy":
        for sx in (50, 54):
            d.text((sx, 12), "z", fill=p["hair_hi"])
    return _outline(img)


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

    out = sys.argv[1] if len(sys.argv) > 1 else r"assets\pixel\v2-preview.png"
    sheet(out)
