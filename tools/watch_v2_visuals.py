"""手表端方案 v2 配图：Q 版像素小人（四皮肤 × 六表情）+ 四页 UI + 四皮肤表盘。

输出到 docs/v2/：
  chibi-skins.png   4 皮肤 × 6 表情（每个 96x120 逻辑像素，2x 显示）
  ui-pages.png      表盘 / 树脂 / 语音 / 皮肤 四页 410x502
  face-skins.png    四套皮肤套在同一张表盘上（2x2）
"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_mock as wm

OUT = os.path.join(HERE, "..", "docs", "v2")
os.makedirs(OUT, exist_ok=True)

INK = (24, 20, 34)
SKIN = (247, 219, 201)
SKIN_SH = (226, 186, 170)
BLUSH = (255, 168, 178)

ACCENT = {
    "yusheng": (255, 210, 122),
    "bishi": (168, 216, 255),
    "sizhi": (255, 92, 122),
    "sisheng": (226, 232, 255),
}

NAMES = {
    "yusheng": "愈生佑翎",
    "bishi": "彼岸双生 · 白希",
    "sizhi": "死之律者",
    "sisheng": "死生之律者",
}
TAGS = {
    "yusheng": "温柔 / 治愈 / 爱操心",
    "bishi": "清冷 / 克制 / 偶尔毒舌",
    "sizhi": "锋利 / 危险 / 护短",
    "sisheng": "沉静 / 辽阔 / 可靠",
}
TRIM = {
    "yusheng": (159, 184, 255),
    "bishi": (143, 184, 255),
    "sizhi": (132, 36, 52),
    "sisheng": (78, 88, 136),
}


def _ell(d, box, fill):
    d.ellipse(box, fill=fill)


def chibi_v2(key, expr="idle", scale=2):
    """96x120 逻辑像素（先 48x60 画，再 2x 最近邻放大）。"""
    p = wm.PAL[key]
    W, H = 48, 60
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hair, hi = p["hair"], p["hi"]
    dress, dress2, eye = p["dress"], p["dress2"], p["eye"]
    acc = ACCENT[key]
    dark = tuple(int(c * 0.62) for c in hair)
    eye_dark = tuple(int(c * 0.55) for c in eye)

    # 披风 / 长发背影
    if key == "bishi":
        d.polygon([(16, 31), (32, 31), (35, 52), (13, 52)], fill=(120, 158, 230))
    if key == "sisheng":
        d.polygon([(12, 28), (36, 28), (39, 56), (9, 56)], fill=(28, 34, 58))

    # 后发
    d.ellipse((9, 0, 39, 36), fill=hair)
    d.rectangle((9, 22, 14, 38), fill=hair)
    d.rectangle((34, 22, 39, 40), fill=hair)
    d.rectangle((10, 36, 14, 40), fill=dark)
    d.rectangle((34, 38, 39, 42), fill=dark)

    # 腿 / 靴
    leg = SKIN if key != "sizhi" else (54, 38, 52)
    d.rectangle((21, 44, 23, 53), fill=leg)
    d.rectangle((25, 44, 27, 53), fill=leg)
    d.rectangle((19, 51, 23, 55), fill=dark)
    d.rectangle((25, 51, 29, 55), fill=dark)
    d.rectangle((19, 51, 23, 52), fill=tuple(min(255, c + 40) for c in dark))
    d.rectangle((25, 51, 29, 52), fill=tuple(min(255, c + 40) for c in dark))

    # 肩 / 披肩
    trim = TRIM[key]
    d.polygon([(15, 30), (33, 30), (35, 37), (13, 37)], fill=trim)
    # 裙
    d.polygon([(17, 33), (31, 33), (36, 48), (12, 48)], fill=dress)
    # 胸饰
    d.polygon([(20, 31), (28, 31), (26, 44), (22, 44)], fill=trim)
    d.rectangle((21, 34, 27, 36), fill=acc if key != "yusheng" else (255, 240, 200))
    # 裙摆
    hem = tuple(int((a + b) / 2) for a, b in zip(dress, trim))
    d.rectangle((12, 46, 36, 48), fill=hem)
    if key == "sizhi":  # 破碎裙摆
        d.rectangle((12, 46, 36, 48), fill=(96, 30, 44))
        for x in range(12, 37, 6):
            d.polygon([(x, 48), (x + 4, 48), (x + 2, 53)], fill=(60, 20, 30))
    if key == "bishi":
        d.polygon([(13, 47), (35, 47), (37, 50), (11, 50)], fill=(112, 150, 224))

    # 手
    d.rectangle((12, 31, 15, 42), fill=SKIN)
    d.rectangle((33, 31, 36, 42), fill=SKIN)
    d.rectangle((12, 40, 15, 42), fill=SKIN_SH)
    d.rectangle((33, 40, 36, 42), fill=SKIN_SH)
    if key == "sizhi":  # 爪形护手
        d.polygon([(11, 38), (16, 38), (16, 43), (11, 43)], fill=(60, 20, 30))
        d.polygon([(32, 38), (37, 38), (37, 43), (32, 43)], fill=(60, 20, 30))

    # 头
    _ell(d, (13, 4, 35, 34), SKIN)
    d.rectangle((22, 30, 26, 33), fill=SKIN_SH)

    # 刘海：中分 + 两侧发帘（下沿 y≈16，不挡眼睛）
    d.polygon([(13, 5), (35, 5), (37, 16), (33, 13), (30, 18), (26, 15),
               (24, 19), (22, 15), (18, 18), (15, 13), (11, 16)], fill=hair)
    d.rectangle((12, 12, 15, 24), fill=hair)
    d.rectangle((33, 12, 36, 26), fill=hair)
    d.rectangle((13, 22, 15, 31), fill=hair)
    d.rectangle((33, 24, 35, 33), fill=hair)
    # 发丝高光
    d.line((17, 7, 23, 6), fill=hi, width=1)
    d.line((27, 6, 32, 8), fill=hi, width=1)
    d.rectangle((12, 26, 13, 33), fill=hi)
    d.rectangle((35, 28, 36, 35), fill=hi)

    # 眼睛
    for ex in (16, 26):
        if expr == "blink":
            d.line((ex, 24, ex + 5, 24), fill=(52, 42, 62), width=1)
            continue
        if expr == "happy":
            d.arc((ex, 19, ex + 6, 27), 200, 340, fill=(52, 42, 62), width=1)
            continue
        top = 21
        h = 8
        if expr == "sleepy":
            h = 5
            top = 23
        if expr == "think":
            top = 21
        # 眼形：上深下浅
        d.rounded_rectangle((ex, top, ex + 5, top + h - 1), radius=2, fill=eye_dark)
        d.rounded_rectangle((ex, top + 1, ex + 5, top + h - 2), radius=2, fill=eye)
        if h > 5:
            d.rectangle((ex + 1, top + h - 3, ex + 4, top + h - 2),
                        fill=tuple(min(255, int(c * 1.5)) for c in eye))
        d.rectangle((ex + 1, top + 1, ex + 2, top + 2), fill=(255, 255, 255))
        d.line((ex, top, ex + 5, top), fill=(46, 38, 58), width=1)
        if expr == "think":
            d.rectangle((ex, top, ex + 5, top + 1), fill=SKIN)
        if expr == "listen":
            d.rectangle((ex + 4, top + 1, ex + 5, top + 2), fill=(255, 255, 255))

    # 腮红 / 嘴
    if expr != "sleepy":
        d.ellipse((13, 26, 17, 29), fill=BLUSH)
        d.ellipse((31, 26, 35, 29), fill=BLUSH)
    if expr == "happy":
        d.ellipse((23, 28, 25, 31), fill=(126, 52, 66))
        d.rectangle((23, 27, 25, 27), fill=(240, 170, 180))
    elif expr == "listen":
        d.ellipse((23, 28, 25, 30), fill=(126, 52, 66))
    elif expr == "sleepy":
        d.line((23, 28, 25, 28), fill=(150, 90, 100), width=1)
    else:
        d.line((22, 28, 26, 28), fill=(150, 80, 90), width=1)
        d.point((22, 27), fill=(150, 80, 90))

    # 皮肤专属配件
    if key == "yusheng":
        d.polygon([(33, 2), (36, 1), (38, 4), (36, 7), (33, 5)], fill=acc)
        d.rectangle((34, 7, 35, 12), fill=acc)
        d.point((29, 4), fill=(255, 240, 200))
    elif key == "bishi":
        for cx, cy in ((35, 6), (38, 9), (32, 9), (35, 12)):
            d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=acc)
        d.ellipse((34, 8, 36, 10), fill=(255, 255, 255))
    elif key == "sizhi":
        d.ellipse((11, 5, 18, 12), fill=(26, 10, 16))
        d.ellipse((13, 7, 16, 10), fill=acc)
        d.polygon([(15, 2), (17, 0), (18, 4), (16, 5)], fill=(60, 24, 34))
        d.point((20, 3), fill=(255, 150, 160))
    else:
        for cx, cy in ((35, 5), (38, 8), (32, 8), (35, 11)):
            d.ellipse((cx - 2, cy - 2, cx + 2, cy + 2), fill=(240, 244, 255))
        d.ellipse((34, 7, 36, 9), fill=acc)

    if key == "sisheng":
        d.line((36, 14, 37, 30), fill=dress2, width=1)
        d.line((12, 16, 11, 32), fill=dress2, width=1)

    # 描边：整体轮廓外扩 1px
    mask = im.split()[3].point(lambda a: 255 if a > 0 else 0)
    edge = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask)
    outline = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    outline.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), edge)
    im = Image.alpha_composite(outline, im)

    im = im.resize((96, 120), Image.NEAREST)
    return im.resize((96 * scale, 120 * scale), Image.NEAREST)


def board_chibi():
    cols = ["idle", "blink", "happy", "think", "sleepy"]
    keys = ["yusheng", "bishi", "sizhi", "sisheng"]
    cw, ch = 192, 240
    pad, gap = 34, 18
    label_w = 190
    header = 118
    row_gap = 40
    W = pad * 2 + label_w + len(cols) * (cw + gap) - gap
    H = header + len(keys) * (ch + row_gap) + pad
    out = Image.new("RGB", (W, H), (6, 7, 12))
    d = ImageDraw.Draw(out)
    d.text((pad, 26), "四套 Q 版皮肤 × 六种表情状态", font=wm.font(30, True), fill=(232, 236, 255))
    d.text((pad, 64), "96×120 逻辑像素 · 16 色 + 透明 · 2× 显示 · 同一骨架换发型/瞳色/服饰/配件",
           font=wm.font(13), fill=(130, 138, 160))
    for j, c in enumerate(cols):
        x = pad + label_w + j * (cw + gap) + cw // 2
        d.text((x, header - 24), c, font=wm.font(13, True), fill=(150, 160, 200), anchor="ma")
    for i, k in enumerate(keys):
        y = header + i * (ch + row_gap)
        d.text((pad, y + ch // 2 - 28), NAMES[k], font=wm.font(18, True), fill=(226, 232, 250))
        d.text((pad, y + ch // 2 - 2), TAGS[k], font=wm.font(11), fill=(120, 128, 150))
        d.text((pad, y + ch // 2 + 20), {"yusheng": "YUSHENG", "bishi": "BISHENG",
                                          "sizhi": "SIZHI", "sisheng": "SISHENG"}[k],
               font=wm.font(10), fill=(86, 94, 116))
        for j, c in enumerate(cols):
            x = pad + label_w + j * (cw + gap)
            d.rounded_rectangle((x - 4, y - 4, x + cw + 4, y + ch + 4), radius=10,
                                fill=(12, 14, 22), outline=(34, 40, 58))
            sp = chibi_v2(k, c, 2)
            out.paste(sp, (x, y), sp)
    path = os.path.join(OUT, "chibi-skins.png")
    out.save(path)
    print(path, out.size)


def face(key, accent=None):
    """单张表盘，可换强调色，用于四皮肤对比。"""
    accent = accent or ACCENT[key]
    blue = accent
    im, d = wm.screen_base()
    wm.gear(d)
    wm.status(d)
    d.text((386, 46), "21:48", font=wm.font(56, True), fill=(198, 194, 228), anchor="ra")
    d.text((386, 110), "11.20 周四", font=wm.font(14), fill=(138, 144, 168), anchor="ra")
    d.text((100, 132), "在线 · 待机中", font=wm.font(10), fill=(138, 144, 168), anchor="ma")
    d.rounded_rectangle((22, 150, 178, 242), radius=14, fill=(12, 14, 24, 178),
                        outline=(96, 106, 156, 150), width=1)
    d.text((100, 162), "树脂", font=wm.font(12), fill=(138, 144, 168), anchor="ma")
    d.text((100, 184), "118 / 200", font=wm.font(22, True), fill=(232, 236, 255), anchor="ma")
    d.rounded_rectangle((36, 220, 164, 228), radius=4, fill=(30, 34, 50, 200))
    d.rounded_rectangle((36, 220, 124, 228), radius=4, fill=blue)
    d.rounded_rectangle((22, 250, 178, 330), radius=14, fill=(12, 14, 24, 178),
                        outline=(96, 106, 156, 150), width=1)
    d.text((100, 262), "委托", font=wm.font(12), fill=(138, 144, 168), anchor="ma")
    d.text((100, 280), "4/4", font=wm.font(22, True), fill=(232, 236, 255), anchor="ma")
    for i in range(4):
        d.ellipse((70 + i * 17, 306, 80 + i * 17, 316), fill=blue)
    d.rounded_rectangle((22, 338, 178, 410), radius=14, fill=(12, 14, 24, 178),
                        outline=(96, 106, 156, 150), width=1)
    d.ellipse((38, 350, 46, 358), fill=(255, 110, 120))
    d.text((52, 346), "树脂已满", font=wm.font(15, True), fill=(232, 236, 255))
    d.text((52, 368), "2 分钟前", font=wm.font(10), fill=(138, 144, 168))
    d.text((52, 386), "点按查看事件", font=wm.font(10), fill=(138, 144, 168))
    d.ellipse((186, 138, 398, 392), outline=blue + (90,), width=1)
    c = chibi_v2(key, "idle", 2)
    im.paste(c, (199, 148), c)
    d.text((292, 398), NAMES[key], font=wm.font(14, True), fill=(232, 236, 255), anchor="ma")
    d.rounded_rectangle((22, 418, 250, 468), radius=25, fill=(58, 26, 38, 205),
                        outline=(160, 60, 86, 210), width=2)
    d.text((136, 443), "按住说话", font=wm.font(19, True), fill=(255, 220, 228), anchor="mm")
    return im


def board_faces():
    keys = ["yusheng", "bishi", "sizhi", "sisheng"]
    pad, gap = 30, 26
    W = pad * 2 + 410 * 2 + gap
    H = pad * 2 + 502 * 2 + gap + 40
    out = Image.new("RGB", (W, H), (6, 7, 12))
    d = ImageDraw.Draw(out)
    for i, k in enumerate(keys):
        x = pad + (i % 2) * (410 + gap)
        y = pad + (i // 2) * (502 + gap)
        out.paste(face(k), (x, y))
        d.text((x + 205, y + 512), NAMES[k], font=wm.font(14, True), fill=(150, 156, 180), anchor="ma")
    path = os.path.join(OUT, "face-skins.png")
    out.save(path)
    print(path, out.size)


def resin_page():
    im, d = wm.screen_base()
    wm.status(d)
    wm.back(d)
    d.text((52, 44), "树脂 / 委托", font=wm.font(25, True), fill=(232, 236, 255))
    d.text((388, 52), "自动同步 · 8s", font=wm.font(11), fill=(138, 144, 168), anchor="ra")
    d.rounded_rectangle((22, 90, 388, 214), radius=18, fill=(12, 14, 24, 190),
                        outline=(96, 106, 156, 160), width=1)
    d.text((42, 106), "开拓力（树脂）", font=wm.font(12), fill=(138, 144, 168))
    d.text((42, 128), "118", font=wm.font(54, True), fill=(232, 236, 255))
    d.text((132, 158), "/ 200", font=wm.font(16), fill=(138, 144, 168))
    d.rounded_rectangle((42, 188, 368, 198), radius=5, fill=(30, 34, 50, 200))
    d.rounded_rectangle((42, 188, 234, 198), radius=5, fill=(122, 162, 255))
    d.text((368, 204), "4:12 后 +1", font=wm.font(9), fill=(138, 144, 168), anchor="ra")

    d.rounded_rectangle((22, 230, 388, 344), radius=18, fill=(12, 14, 24, 190),
                        outline=(96, 106, 156, 160), width=1)
    d.text((42, 246), "每日委托", font=wm.font(12), fill=(138, 144, 168))
    d.text((42, 264), "4 / 4", font=wm.font(30, True), fill=(232, 236, 255))
    d.text((150, 276), "已完成", font=wm.font(11), fill=(120, 220, 160))
    for i in range(4):
        d.rounded_rectangle((42 + i * 26, 310, 60 + i * 26, 328), radius=6,
                            fill=(120, 220, 160, 60), outline=(120, 220, 160))
        d.line((46 + i * 26, 320, 51 + i * 26, 325), fill=(120, 220, 160), width=2)
        d.line((51 + i * 26, 325, 58 + i * 26, 314), fill=(120, 220, 160), width=2)

    d.rounded_rectangle((22, 360, 388, 470), radius=18, fill=(12, 14, 24, 190),
                        outline=(96, 106, 156, 160), width=1)
    d.text((42, 376), "今日记录", font=wm.font(12), fill=(138, 144, 168))
    for i, (t, s) in enumerate([("08:12  树脂 160 → 200", "满"),
                                ("12:40  委托 0 → 4", "完成"),
                                ("18:05  体力 120 / 160", "在线")]):
        yy = 400 + i * 24
        d.ellipse((44, yy + 4, 50, yy + 10), fill=(122, 162, 255))
        d.text((60, yy), t, font=wm.font(11), fill=(206, 212, 232))
        d.text((368, yy), s, font=wm.font(10), fill=(138, 144, 168), anchor="ra")
    d.text((205, 484), "点按事件卡看全部", font=wm.font(10), fill=(110, 118, 140), anchor="ma")
    return im


def board_pages():
    pages = [face("yusheng"), resin_page(), wm.voice(), wm.skins(0)]
    titles = ["表盘 · 默认页", "树脂 / 委托", "语音 · 按住说话", "皮肤 · 四宫格"]
    gap, pad, cap = 26, 26, 34
    n = 4
    out = Image.new("RGB", (pad * 2 + 410 * n + gap * (n - 1), 502 + cap + pad * 2), (3, 4, 8))
    for i, s in enumerate(pages):
        out.paste(s, (pad + i * (410 + gap), pad))
    d = ImageDraw.Draw(out)
    for i, t in enumerate(titles):
        d.text((pad + i * (410 + gap) + 205, pad + 502 + 10), t,
               font=wm.font(13), fill=(150, 156, 180), anchor="ma")
    path = os.path.join(OUT, "ui-pages.png")
    out.save(path)
    print(path, out.size)


if __name__ == "__main__":
    board_chibi()
    board_faces()
    board_pages()
