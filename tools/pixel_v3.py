# -*- coding: utf-8 -*-
"""pixel_v3：在 v2 基础上修侧发、把手/臂画在头发之上，并导出到 gen_watch_assets。"""

import sys

from PIL import Image, ImageDraw

import pixel_v2 as P2

W, H, OUT = P2.W, P2.H, P2.OUT


def hair_back(d, p, key, cy):
    if key == "elysia":
        d.ellipse((16, 9 + cy, 48, 43 + cy), fill=p["hair_mid"])
        d.ellipse((13, 25 + cy, 20, 50 + cy), fill=p["hair_mid"])
        d.ellipse((44, 25 + cy, 51, 50 + cy), fill=p["hair_mid"])
        d.ellipse((13, 44 + cy, 19, 52 + cy), fill=p["hair_sh"])
        d.ellipse((45, 44 + cy, 51, 52 + cy), fill=p["hair_sh"])
        for cx0 in (18, 34):
            d.arc((cx0, 1 + cy, cx0 + 12, 14 + cy), 0, 360, fill=p["hair_hi"], width=3)
            d.arc((cx0 + 1, 2 + cy, cx0 + 11, 13 + cy), 0, 360, fill=p["accent"], width=1)
    else:
        d.ellipse((17, 10 + cy, 47, 42 + cy), fill=p["hair_mid"])
        d.ellipse((14, 24 + cy, 21, 48 + cy), fill=p["hair_mid"])
        d.ellipse((43, 24 + cy, 50, 48 + cy), fill=p["hair_mid"])
        d.ellipse((14, 42 + cy, 21, 48 + cy), fill=p["hair_sh"])
        d.ellipse((43, 42 + cy, 50, 48 + cy), fill=p["hair_sh"])
    d.arc((20, 10 + cy, 44, 36 + cy), 205, 295, fill=p["hair_top"], width=2)


def head(d, p, key, cy):
    hair_back(d, p, key, cy)
    d.ellipse((20, 15 + cy, 44, 42 + cy), fill=p["skin_mid"])
    d.ellipse((21, 16 + cy, 43, 24 + cy), fill=p["skin_hi"])
    d.rectangle((24, 41 + cy, 40, 42 + cy), fill=p["skin_sh"])
    d.rectangle((20, 12 + cy, 44, 20 + cy), fill=p["hair_mid"])
    d.polygon([(20, 20 + cy), (26, 25 + cy), (25, 15 + cy)], fill=p["hair_mid"])
    d.polygon([(44, 20 + cy), (38, 25 + cy), (39, 15 + cy)], fill=p["hair_mid"])
    d.polygon([(24, 20 + cy), (27, 20 + cy), (26, 23 + cy)], fill=p["hair_sh"])
    d.polygon([(37, 20 + cy), (40, 20 + cy), (38, 23 + cy)], fill=p["hair_sh"])
    d.arc((21, 10 + cy, 43, 28 + cy), 195, 345, fill=p["hair_hi"], width=2)
    P2._ornament(d, p, key, cy)


def face(d, p, cy, expr):
    ey = 26 + cy
    if expr in ("blink", "sleepy"):
        d.line((25, ey + 4, 31, ey + 4), fill=OUT, width=2)
        d.line((33, ey + 4, 39, ey + 4), fill=OUT, width=2)
    elif expr == "happy":
        d.arc((24, ey + 1, 32, ey + 8), 200, 340, fill=OUT, width=2)
        d.arc((32, ey + 1, 40, ey + 8), 200, 340, fill=OUT, width=2)
    else:
        for x0 in (25, 33):
            d.rectangle((x0, ey, x0 + 5, ey + 4), fill=(255, 255, 255))
            d.rectangle((x0, ey, x0 + 5, ey), fill=OUT)
            d.rectangle((x0 + 1, ey + 1, x0 + 4, ey + 4), fill=p["eye_mid"])
            d.rectangle((x0 + 2, ey + 1, x0 + 3, ey + 2), fill=p["eye_hi"])
            d.rectangle((x0 + 2, ey + 2, x0 + 2, ey + 3), fill=(255, 255, 255))
            d.rectangle((x0 + 4, ey + 3, x0 + 4, ey + 4), fill=p["eye_dk"])
    d.rectangle((22, ey + 7, 24, ey + 7), fill=p["blush"])
    d.rectangle((40, ey + 7, 42, ey + 7), fill=p["blush"])
    if expr in ("happy", "listen"):
        d.rectangle((31, ey + 8, 33, ey + 10), fill=(196, 92, 100))
    elif expr == "think":
        d.line((31, ey + 9, 34, ey + 9), fill=(190, 112, 104))
    else:
        d.rectangle((31, ey + 9, 33, ey + 9), fill=(198, 108, 112))


def arms(d, p, cy, arm_up):
    if arm_up:
        d.rectangle((44, 40 + cy, 46, 50 + cy), fill=p["skin_mid"])
        d.rectangle((43, 36 + cy, 48, 41 + cy), fill=p["skin_mid"])
        d.rectangle((44, 37 + cy, 46, 38 + cy), fill=p["skin_sh"])
        d.rectangle((19, 52 + cy, 22, 59 + cy), fill=p["skin_mid"])
        return
    d.rectangle((21, 49 + cy, 23, 58 + cy), fill=p["skin_mid"])
    d.rectangle((41, 49 + cy, 43, 58 + cy), fill=p["skin_mid"])
    d.rectangle((20, 57 + cy, 24, 60 + cy), fill=p["skin_mid"])
    d.rectangle((40, 57 + cy, 44, 60 + cy), fill=p["skin_mid"])
    d.rectangle((20, 59 + cy, 24, 60 + cy), fill=p["skin_sh"])
    d.rectangle((40, 59 + cy, 44, 60 + cy), fill=p["skin_sh"])


def sprite(key, expr="idle", frame=0):
    p = P2.PAL[key]
    bob = 1 if frame else 0
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P2._body(d, p, key, bob, expr == "wave")
    head(d, p, key, bob)
    arms(d, p, bob, expr == "wave")
    face(d, p, bob, expr)
    if expr == "happy":
        for (sx, sy) in ((11, 12), (53, 18), (52, 36)):
            d.line((sx, sy - 2, sx, sy + 2), fill=p["gold_hi"])
            d.line((sx - 2, sy, sx + 2, sy), fill=p["gold_hi"])
    return P2._outline(img)


P2.sprite = sprite

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else r"..\assets\pixel\v2-preview.png"
    P2.sheet(out)
