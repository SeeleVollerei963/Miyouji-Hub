"""生成手表端 UI 概念图（410x502 四屏）。
用法: python tools/watch_mock.py
输出: docs/watch-ui-mock.png
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, random, math

W, H = 410, 502
BG = (5, 6, 10)
PANEL = (10, 11, 18)
STROKE = (38, 44, 66)
TXT = (232, 236, 255)
SUB = (138, 144, 168)
BLUE = (122, 162, 255)
TIME = (178, 172, 214)
CARD = (12, 14, 24, 178)
CARD_LINE = (96, 106, 156, 150)
BG_PATH = os.path.join(os.path.dirname(__file__), "..", "docs", "bg-pack", "tree30", "f_000030.jpg")
_BG = None


def font(sz, bold=False):
    paths = ([r"C:\Windows\Fonts\msyhbd.ttc"] if bold else []) + [
        r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"]
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except OSError:
                pass
    return ImageFont.load_default()


PAL = {
    "yusheng": dict(hair=(58, 53, 80), hi=(96, 88, 130), eye=(111, 140, 255),
                    dress=(232, 236, 255), dress2=(159, 184, 255), accent=(255, 210, 122)),
    "bishi": dict(hair=(223, 230, 255), hi=(255, 255, 255), eye=(127, 212, 255),
                  dress=(223, 233, 255), dress2=(143, 184, 255), accent=(168, 216, 255)),
    "sizhi": dict(hair=(42, 26, 34), hi=(80, 44, 58), eye=(255, 77, 109),
                  dress=(42, 15, 24), dress2=(255, 92, 122), accent=(255, 157, 176)),
    "sisheng": dict(hair=(44, 47, 74), hi=(74, 80, 120), eye=(143, 176, 255),
                    dress=(26, 31, 51), dress2=(201, 214, 255), accent=(232, 236, 255)),
}


def chibi(key, scale=2):
    p = PAL[key]
    w, h = 96, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    skin = (243, 215, 196)
    blush = (255, 170, 180)
    d.ellipse((14, 6, 82, 74), fill=p["hair"])
    d.rectangle((14, 40, 24, 84), fill=p["hair"])
    d.rectangle((72, 40, 82, 84), fill=p["hair"])
    d.polygon([(36, 58), (60, 58), (72, 94), (24, 94)], fill=p["dress"])
    d.polygon([(38, 58), (58, 58), (52, 78), (44, 78)], fill=p["dress2"])
    d.rectangle((40, 90, 44, 108), fill=p["dress2"])
    d.rectangle((52, 90, 56, 108), fill=p["dress2"])
    d.rectangle((38, 104, 46, 110), fill=p["hair"])
    d.rectangle((50, 104, 58, 110), fill=p["hair"])
    d.rectangle((26, 62, 34, 88), fill=skin)
    d.rectangle((62, 62, 70, 88), fill=skin)
    d.ellipse((24, 24, 72, 66), fill=skin)
    d.polygon([(24, 30), (30, 16), (48, 12), (66, 16), (72, 30),
               (66, 26), (58, 34), (48, 26), (38, 34), (30, 26)], fill=p["hair"])
    d.rectangle((22, 26, 28, 58), fill=p["hair"])
    d.rectangle((68, 26, 74, 58), fill=p["hair"])
    for x in (36, 54):
        d.rounded_rectangle((x, 38, x + 9, 52), radius=3, fill=p["eye"])
        d.rectangle((x + 1, 39, x + 4, 44), fill=(255, 255, 255))
        d.rectangle((x + 6, 47, x + 8, 50), fill=(30, 30, 60))
    d.ellipse((30, 52, 38, 57), fill=blush)
    d.ellipse((60, 52, 68, 57), fill=blush)
    d.line((46, 56, 50, 56), fill=(150, 80, 90), width=1)
    if key == "yusheng":
        d.ellipse((66, 10, 78, 22), fill=p["accent"])
    elif key == "bishi":
        d.polygon([(70, 12), (76, 4), (82, 12), (76, 20)], fill=p["accent"])
    elif key == "sizhi":
        d.ellipse((18, 12, 30, 24), fill=p["accent"])
        d.ellipse((22, 16, 26, 20), fill=(30, 10, 15))
    else:
        d.ellipse((64, 8, 80, 24), fill=p["accent"])
        d.ellipse((70, 14, 74, 18), fill=(60, 70, 110))
    return im.resize((w * scale, h * scale), Image.NEAREST)


def _compose_bg(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = max(W / w, H / h)
    im = im.resize((int(w * s + 0.5), int(h * s + 0.5)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).convert("RGBA")
    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (4, 5, 9, 120)))
    blurred = im.filter(ImageFilter.GaussianBlur(10))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for yy in range(H):
        if 48 <= yy <= 468:
            a = 255
            if yy < 72:
                a = int(255 * (yy - 48) / 24)
            if yy > 444:
                a = int(255 * (468 - yy) / 24)
            md.line((0, yy, W, yy), fill=a)
    return Image.composite(blurred, im, mask)


def screen_base(bg_path=None):
    """背景图 + 暗化 + 交互带模糊（上边界 ☰ 下沿，下边界按钮下沿）。"""
    global _BG
    if bg_path is None:
        if _BG is None:
            _BG = _compose_bg(BG_PATH)
        im = _BG.copy()
    else:
        im = _compose_bg(bg_path)
    return im, ImageDraw.Draw(im)


def status(d, y=22):
    f = font(11)
    d.rounded_rectangle((150, y, 196, y + 15), radius=4, fill=(16, 20, 30))
    d.text((158, y + 2), "BLE", font=f, fill=(120, 220, 180))
    d.text((180, y + 2), "WiFi", font=f, fill=(120, 200, 255))
    d.rounded_rectangle((300, y - 1, 362, y + 13), radius=3, outline=SUB, width=1)
    d.rectangle((362, y + 3, 365, y + 9), fill=SUB)
    d.rectangle((303, y + 2, 355, y + 10), fill=(120, 220, 160))
    d.text((270, y), "78%", font=f, fill=TXT)


def gear(d, cx=384, cy=33, r=9, c=(210, 218, 240)):
    for k in range(8):
        a = k * math.pi / 4
        d.line((cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2),
                cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3)), fill=c, width=2)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=2)
    d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), outline=c, width=2)


def back(d):
    d.text((22, 36), "←", font=font(24), fill=TXT)


def home(key, bg_path=None):
    im, d = screen_base(bg_path)
    gear(d)
    status(d)
    # 时间右对齐；颜色比纯白深一度（带背景紫调）
    d.text((388, 40), "21:48", font=font(64, True), fill=TIME, anchor="ra")
    d.text((388, 112), "11.20 周四", font=font(14), fill=SUB, anchor="ra")
    # 在线状态移到树脂卡上方
    d.text((100, 132), "在线 · 待机中", font=font(10), fill=SUB, anchor="ma")
    # 左列：树脂
    d.rounded_rectangle((22, 150, 178, 242), radius=14, fill=CARD,
                        outline=CARD_LINE, width=1)
    d.text((100, 162), "树脂", font=font(12), fill=SUB, anchor="ma")
    d.text((100, 184), "118 / 200", font=font(22, True), fill=TXT, anchor="ma")
    d.rounded_rectangle((36, 220, 164, 228), radius=4, fill=(30, 34, 50, 200))
    d.rounded_rectangle((36, 220, 124, 228), radius=4, fill=BLUE)
    # 左列：委托
    d.rounded_rectangle((22, 250, 178, 330), radius=14, fill=CARD,
                        outline=CARD_LINE, width=1)
    d.text((100, 262), "委托", font=font(12), fill=SUB, anchor="ma")
    d.text((100, 280), "4/4", font=font(22, True), fill=TXT, anchor="ma")
    for i in range(4):
        d.ellipse((70 + i * 17, 306, 80 + i * 17, 316), fill=(120, 220, 160))
    # 左列：事件卡
    d.rounded_rectangle((22, 338, 178, 410), radius=14, fill=CARD,
                        outline=CARD_LINE, width=1)
    d.ellipse((38, 350, 46, 358), fill=(255, 110, 120))
    d.text((52, 346), "树脂已满", font=font(15, True), fill=TXT)
    d.text((52, 368), "2 分钟前", font=font(10), fill=SUB)
    d.text((52, 386), "点按查看事件", font=font(10), fill=SUB)
    # 右侧像素小人
    d.ellipse((186, 138, 398, 392), outline=(120, 150, 235, 150), width=2)
    d.ellipse((192, 144, 392, 386), outline=(30, 40, 70, 120), width=1)
    c = chibi(key, 2)
    im.paste(c, (199, 148), c)
    names = {"yusheng": "愈生佑翎", "bishi": "彼岸双生 · 白希",
             "sizhi": "死之律者", "sisheng": "死生之律者"}
    d.text((292, 398), names[key], font=font(14, True), fill=TXT, anchor="ma")
    # 底部按钮
    d.rounded_rectangle((22, 418, 250, 468), radius=25, fill=(58, 26, 38, 205),
                        outline=(160, 60, 86, 210), width=2)
    d.text((136, 443), "按住说话", font=font(19, True), fill=(255, 220, 228), anchor="mm")
    return im


def skins(selected=0):
    im, d = screen_base()
    status(d)
    back(d)
    d.text((52, 44), "皮肤", font=font(25, True), fill=TXT)
    d.text((382, 52), "长按预览", font=font(11), fill=SUB, anchor="ra")
    keys = ["yusheng", "bishi", "sizhi", "sisheng"]
    names = ["愈生佑翎", "彼岸双生", "死之律者", "死生之律者"]
    pos = [(22, 86), (214, 86), (22, 286), (214, 286)]
    for i, (k, nm) in enumerate(zip(keys, names)):
        x, y = pos[i]
        sel = (i == selected)
        d.rounded_rectangle((x, y, x + 174, y + 184), radius=16, fill=(18, 20, 32, 178),
                            outline=(BLUE if sel else (96, 106, 156, 150)), width=(3 if sel else 1))
        c = chibi(k, 1)
        im.paste(c, (x + 39, y + 18), c)
        d.text((x + 87, y + 148), nm, font=font(14, True),
               fill=(TXT if sel else SUB), anchor="ma")
        if sel:
            d.ellipse((x + 78, y + 168, x + 96, y + 176), fill=BLUE)
    d.text((205, 488), "左右滑动切换", font=font(11), fill=SUB, anchor="ma")
    return im


def _icon(d, kind, x, y, c=(150, 170, 220)):
    if kind == "watch":
        d.ellipse((x, y, x + 18, y + 18), outline=c, width=2)
        d.line((x + 9, y + 5, x + 9, y + 9), fill=c, width=2)
        d.line((x + 9, y + 9, x + 13, y + 11), fill=c, width=2)
    elif kind == "resin":
        d.polygon([(x + 9, y + 2), (x + 16, y + 10), (x + 9, y + 17), (x + 2, y + 10)],
                  outline=c, width=2)
    elif kind == "event":
        d.rounded_rectangle((x + 3, y + 4, x + 15, y + 14), radius=4, outline=c, width=2)
        d.line((x + 6, y + 17, x + 12, y + 17), fill=c, width=2)
    elif kind == "voice":
        d.rounded_rectangle((x + 6, y + 2, x + 12, y + 12), radius=3, outline=c, width=2)
        d.arc((x + 3, y + 7, x + 15, y + 18), 0, 180, fill=c, width=2)
        d.line((x + 9, y + 17, x + 9, y + 20), fill=c, width=2)
    elif kind == "skin":
        for dx in (0, 10):
            for dy in (0, 10):
                d.rectangle((x + dx, y + dy, x + dx + 8, y + dy + 8), outline=c, width=2)
    elif kind == "settings":
        d.ellipse((x + 3, y + 3, x + 15, y + 15), outline=c, width=2)
        d.ellipse((x + 7, y + 7, x + 11, y + 11), outline=c, width=2)
    elif kind == "perm":
        d.polygon([(x + 3, y + 2), (x + 15, y + 2), (x + 15, y + 10), (x + 9, y + 18),
                   (x + 3, y + 10)], outline=c, width=2)
    elif kind == "log":
        for i in range(3):
            d.line((x + 2, y + 4 + i * 5, x + 16, y + 4 + i * 5), fill=c, width=2)
    elif kind == "privacy":
        d.rounded_rectangle((x + 2, y + 7, x + 16, y + 18), radius=3, outline=c, width=2)
        d.arc((x + 5, y + 1, x + 13, y + 9), 180, 360, fill=c, width=2)
    elif kind == "legal":
        d.rectangle((x + 3, y + 1, x + 13, y + 18), outline=c, width=2)
        d.line((x + 6, y + 6, x + 10, y + 6), fill=c, width=1)
        d.line((x + 6, y + 10, x + 10, y + 10), fill=c, width=1)
    elif kind == "bg":
        d.rectangle((x + 2, y + 3, x + 16, y + 17), outline=c, width=2)
        d.polygon([(x + 4, y + 15), (x + 9, y + 8), (x + 14, y + 15)], fill=c)
        d.ellipse((x + 11, y + 5, x + 15, y + 9), fill=c)


def _setting_card(d, x, y, kind, label, accent=False):
    d.rounded_rectangle((x, y, x + 174, y + 30), radius=10, fill=CARD,
                        outline=(BLUE if accent else CARD_LINE), width=1)
    _icon(d, kind, x + 10, y + 6, BLUE if accent else (150, 166, 206))
    d.text((x + 34, y + 9), label, font=font(11), fill=TXT if accent else (206, 212, 232))
    d.text((x + 164, y + 7), "›", font=font(13, True), fill=(110, 120, 150), anchor="ra")


def settings():
    im, d = screen_base()
    status(d)
    back(d)
    d.text((52, 44), "设置", font=font(25, True), fill=TXT)
    d.text((52, 76), "希儿终端 · 偏好", font=font(10), fill=SUB)

    groups = [
        ("功能", [("voice", "语音唤醒"), ("watch", "抬腕亮屏"),
                  ("perm", "触摸手势"), ("bg", "动态背景")]),
        ("权限", [("voice", "麦克风"), ("privacy", "通知"),
                  ("settings", "后台联网"), ("log", "传感器")]),
        ("数据", [("log", "日志"), ("privacy", "隐私"),
                  ("privacy", "清除数据"), ("log", "导出")]),
        ("关于", [("legal", "开源许可"), ("legal", "隐私政策"),
                  ("legal", "用户协议"), ("legal", "素材版权")]),
    ]
    y = 96
    for label, items in groups:
        d.text((22, y), label, font=font(10), fill=SUB)
        for i, (kind, text) in enumerate(items):
            _setting_card(d, 22 + (i % 2) * 192, y + 16 + (i // 2) * 34, kind, text)
        y += 16 + 68
    # 背景更换：整行入口
    d.rounded_rectangle((22, 446, 388, 490), radius=12, fill=CARD,
                        outline=(*BLUE, 170), width=1)
    _icon(d, "bg", 34, 458, BLUE)
    d.text((58, 456), "背景更换", font=font(14, True), fill=TXT)
    d.text((58, 476), "静态 2 · 动态 2", font=font(9), fill=SUB)
    d.text((372, 462), "›", font=font(16, True), fill=(110, 120, 150), anchor="ra")
    return im


def voice():
    im, d = screen_base()
    status(d)
    back(d)
    d.text((52, 44), "语音", font=font(25, True), fill=TXT)
    d.rounded_rectangle((181, 86, 229, 134), radius=18, fill=(40, 44, 64), outline=BLUE, width=2)
    d.rectangle((199, 98, 211, 120), fill=(220, 226, 245))
    d.arc((191, 112, 219, 136), 0, 180, fill=(220, 226, 245), width=2)
    d.line((205, 136, 205, 146), fill=(220, 226, 245), width=2)
    random.seed(7)
    for i in range(18):
        x = 70 + i * 15
        hgt = random.randint(6, 38)
        d.rounded_rectangle((x, 180 - hgt // 2, x + 7, 180 + hgt // 2), radius=3,
                            fill=BLUE if i % 3 else (90, 120, 200))
    d.text((205, 206), "正在听…", font=font(12), fill=SUB, anchor="ma")
    d.rounded_rectangle((28, 232, 382, 300), radius=14, fill=(16, 18, 28, 178),
                        outline=(96, 106, 156, 150), width=1)
    d.text((44, 244), "「可莉的圣遗物怎么选？」", font=font(18, True), fill=TXT)
    d.text((44, 276), "可莉 · 圣遗物", font=font(11), fill=SUB)
    d.rounded_rectangle((28, 316, 382, 444), radius=14, fill=(20, 24, 42, 178),
                        outline=(70, 95, 155, 160), width=1)
    d.text((44, 328), "希儿", font=font(13, True), fill=BLUE)
    d.text((44, 350), "先看主词条：暴击率 / 暴击伤害，", font=font(13), fill=TXT)
    d.text((44, 374), "再看套装。可莉优先「魔女套」，", font=font(13), fill=TXT)
    d.text((44, 398), "四件套吃满火伤加成。", font=font(13), fill=TXT)
    d.text((44, 424), "要我把词条优先级列出来吗？", font=font(12), fill=SUB)
    d.text((205, 470), "松手发送 · 长按说话", font=font(11), fill=SUB, anchor="ma")
    return im


def main():
    s1, s2, s3, s4 = home("yusheng"), skins(1), voice(), settings()
    gap, pad, cap = 26, 26, 34
    n = 4
    out = Image.new("RGB", (pad * 2 + W * n + gap * (n - 1), H + cap + pad * 2), (3, 4, 8))
    for i, s in enumerate([s1, s2, s3, s4]):
        out.paste(s, (pad + i * (W + gap), pad))
    d = ImageDraw.Draw(out)
    for i, t in enumerate(["表盘 · 愈生佑翎", "皮肤 · 四宫格",
                           "语音 · 按住说话", "设置 · 最右独立入口"]):
        d.text((pad + i * (W + gap) + W // 2, pad + H + 10), t,
               font=font(13), fill=(150, 156, 180), anchor="ma")
    path = os.path.join(os.path.dirname(__file__), "..", "docs", "watch-ui-mock.png")
    out.save(os.path.abspath(path))
    print(out.size)


if __name__ == "__main__":
    main()
