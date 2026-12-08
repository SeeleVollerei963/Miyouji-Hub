# -*- coding: utf-8 -*-
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest'
ASSETS = os.path.join(ROOT, 'assets')
OUT = os.path.join(ROOT, 'visuals')
os.makedirs(OUT, exist_ok=True)

FONT_DIR = r'C:\Windows\Fonts'
def F(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
def yahei(size): return F('msyh.ttc', size)
def yahei_b(size): return F('msyhbd.ttc', size)
def deng(size): return F('Deng.ttf', size)
def deng_b(size): return F('Dengb.ttf', size)
def num(size): return F('bahnschrift.ttf', size)

INK = (242, 240, 247)
MUTED = (156, 150, 170)
GOLD = (217, 180, 106)
ICE = (143, 184, 255)
CRIMSON = (190, 62, 82)
BG = (11, 9, 18)

def lerp(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

def gradient(w, h, top, bottom, angle=90):
    # angle 90 = vertical
    y = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top, dtype=np.float32) * (1 - y) + np.array(bottom, dtype=np.float32) * y
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')

def radial_glow(w, h, center, radius, color, strength=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / radius
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[:, :, 0] = color[0]; layer[:, :, 1] = color[1]; layer[:, :, 2] = color[2]
    layer[:, :, 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(layer, 'RGBA')

def add_noise(img, amount=6):
    arr = np.array(img).astype(np.int16)
    noise = np.random.normal(0, amount, arr.shape[:2])[:, :, None]
    arr[:, :, :3] = np.clip(arr[:, :, :3] + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def text(d, xy, s, font, fill=INK, anchor='la', spacing=10, stroke_width=0, stroke_fill=None):
    d.multiline_text(xy, s, font=font, fill=fill, anchor=anchor, spacing=spacing,
                     stroke_width=stroke_width, stroke_fill=stroke_fill)

def text_size(d, s, font, spacing=10):
    b = d.multiline_textbbox((0, 0), s, font=font, spacing=spacing)
    return b[2] - b[0], b[3] - b[1]

def fit_text(d, s, font_path, max_size, max_width, min_size=10):
    size = max_size
    while size > min_size:
        f = F(font_path, size)
        if d.textlength(s, font=f) <= max_width:
            return f
        size -= 1
    return F(font_path, min_size)

def character(name, height):
    p = os.path.join(ASSETS, 'characters', name + '.png')
    im = Image.open(p).convert('RGBA')
    w = int(im.width * height / im.height)
    return im.resize((w, height), Image.LANCZOS)

def paste_character(base, name, center_x, bottom_y, height, glow_color=None, glow=90):
    ch = character(name, height)
    x = int(center_x - ch.width / 2); y = int(bottom_y - ch.height)
    if glow_color:
        aura = Image.new('RGBA', (ch.width + glow * 2, ch.height + glow * 2), (0, 0, 0, 0))
        a = ch.split()[3].point(lambda v: int(v * 0.55))
        solid = Image.new('RGBA', ch.size, glow_color + (255,))
        aura.paste(solid, (glow, glow), a)
        aura = aura.filter(ImageFilter.GaussianBlur(glow * 0.7))
        base.alpha_composite(aura, (x - glow, y - glow))
    base.alpha_composite(ch, (x, y))
    return ch

def arrow(d, p1, p2, color=(180, 190, 220, 180), width=2, dash=None, head=10):
    x1, y1 = p1; x2, y2 = p2
    if dash:
        dist = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(dist / (dash * 2)))
        for i in range(n):
            t0 = i * 2 * dash / dist; t1 = min(1, (i * 2 + 1) * dash / dist)
            d.line([(x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0),
                    (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1)], fill=color, width=width)
    else:
        d.line([p1, p2], fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (-0.45, 0.45):
        d.line([(x2, y2), (x2 - head * math.cos(ang + s), y2 - head * math.sin(ang + s))],
               fill=color, width=width)

def label_pill(d, xy, s, font, fg, bg, pad_x=12, pad_y=6, radius=99, outline=None):
    w, h = text_size(d, s, font)
    x, y = xy
    rrect(d, (x, y, x + w + pad_x * 2, y + h + pad_y * 2), radius, fill=bg, outline=outline)
    text(d, (x + pad_x, y + pad_y), s, font, fg)
    return (x + w + pad_x * 2, y + h + pad_y * 2)

def save(img, name):
    path = os.path.join(OUT, name)
    img.convert('RGB').save(path, quality=95)
    print('saved', path, img.size)

# ---------------------------------------------------------------- cover
def make_cover():
    W, H = 1600, 2200
    bg = gradient(W, H, (18, 14, 30), (5, 5, 10))
    bg.alpha_composite(radial_glow(W, H, (1100, 900), 900, (80, 110, 220), 0.18))
    bg.alpha_composite(radial_glow(W, H, (300, 300), 700, (160, 40, 60), 0.10))
    d = ImageDraw.Draw(bg)
    # frame lines
    d.rectangle((60, 60, W - 60, H - 60), outline=(180, 160, 120, 45), width=1)
    d.line([(60, 220), (W - 60, 220)], fill=(180, 160, 120, 35), width=1)
    text(d, (100, 100), 'SEELE  AGEST', num(30), GOLD)
    text(d, (W - 100, 100), 'SYSTEM  DESIGN  /  V1.0', num(22), (190, 180, 160), anchor='ra')
    # character
    paste_character(bg, 'sisheng_lvzhe', 1180, 1720, 1200, glow_color=(90, 130, 230), glow=110)
    # soft left-side shade (no hard seam)
    ov = np.zeros((H, W, 4), dtype=np.uint8)
    xs = np.arange(W)[None, :]
    alpha = np.clip((980 - xs) / 520.0, 0, 1) ** 1.4 * 170
    ov[:, :, 0] = 8; ov[:, :, 1] = 7; ov[:, :, 2] = 14
    ov[:, :, 3] = np.repeat(alpha.astype(np.uint8), H, axis=0)
    bg.alpha_composite(Image.fromarray(ov, 'RGBA'))
    d = ImageDraw.Draw(bg)
    text(d, (100, 340), '希儿', yahei_b(150), (248, 244, 238))
    text(d, (100, 520), 'AGEST', num(160), GOLD)
    text(d, (106, 720), '实体原神助手 · 系统设计方案', yahei(46), (225, 220, 232))
    text(d, (106, 790), '一个住在手机里、戴在手腕上、看得见提瓦特的希儿。', yahei(26), (170, 165, 182))
    # feature lines
    feats = [('01', '双端算力 2 : 8', '手表负责在场，手机负责思考'),
             ('02', 'GPT-SoVITS 声线', '微调 · ONNX · 端侧推理'),
             ('03', '四套 Q 版 Spine', '愈生佑翎 / 彼岸双生 / 死之律者 / 死生之律者'),
             ('04', '在线 Agent / 离线桌宠', '断网也能陪着你')]
    yy = 1020
    for no, t1, t2 in feats:
        text(d, (106, yy), no, num(26), GOLD)
        text(d, (170, yy - 4), t1, yahei_b(32), (240, 236, 244))
        text(d, (170, yy + 40), t2, yahei(21), (160, 154, 172))
        d.line([(106, yy + 90), (760, yy + 90)], fill=(180, 160, 120, 32), width=1)
        yy += 120
    text(d, (106, 2000), '2026 · 个人项目 · 仅供学习与自用', yahei(20), (130, 124, 142))
    text(d, (W - 100, 2000), 'DESIGN  DOCUMENT', num(20), (150, 140, 120), anchor='ra')
    save(bg, '00_封面.png')

# ---------------------------------------------------------------- skins
SKINS = [
    dict(key='yusheng_youling', name='愈生佑翎', en='YUSHENG  YOULING', tag='温柔 · 治愈 · 有点爱操心',
         bg1=(34, 30, 44), bg2=(14, 12, 20), accent=(232, 210, 176), accent2=(168, 200, 255),
         anims=['idle', 'walk', 'wave', 'cheer', 'clap', 'think', 'transport', 'crossarms']),
    dict(key='bisheng_baixi', name='彼岸双生 · 白希', en='BISHENG  BAIXI', tag='清冷 · 克制 · 偶尔毒舌',
         bg1=(18, 24, 44), bg2=(7, 9, 18), accent=(200, 216, 255), accent2=(96, 116, 255),
         anims=['idle', 'walk', 'wave', 'cheer', 'clap', 'think']),
    dict(key='sizhi_lvzhe', name='死之律者', en='SIZHI  LVZHE', tag='锋利 · 危险 · 护短',
         bg1=(34, 12, 20), bg2=(10, 5, 8), accent=(230, 96, 112), accent2=(179, 18, 46),
         anims=['idle', 'walk', 'wave', 'claws']),
    dict(key='sisheng_lvzhe', name='死生之律者', en='SISHENG  LVZHE', tag='沉静 · 辽阔 · 可靠',
         bg1=(10, 24, 48), bg2=(4, 7, 14), accent=(150, 196, 255), accent2=(232, 240, 255),
         anims=['idle', 'walk', 'wave', 'cheer', 'clap', 'think', 'aerobics', 'meditation']),
]

def make_skins():
    W, H = 1920, 1080
    bg = gradient(W, H, (14, 12, 24), (5, 5, 9))
    bg.alpha_composite(radial_glow(W, H, (960, 500), 1000, (80, 100, 200), 0.10))
    d = ImageDraw.Draw(bg)
    text(d, (70, 52), '四套 Q 版 Spine · 四种相处方式', yahei_b(46), (242, 238, 246))
    text(d, (72, 118), '同一段记忆，不同的语气与动作。皮肤不是换皮，是换一种“她在场”的方式。', yahei(22), (160, 154, 172))
    text(d, (W - 70, 60), 'SPINE 4.1.24  /  PMA  /  30 FPS', num(20), (190, 170, 130), anchor='ra')
    card_w, card_h = 420, 850
    gap = 26
    start_x = (W - card_w * 4 - gap * 3) // 2
    top = 160
    for i, s in enumerate(SKINS):
        x = start_x + i * (card_w + gap)
        card = gradient(card_w, card_h, s['bg1'], s['bg2'])
        cd = ImageDraw.Draw(card)
        # subtle grid
        for gx in range(0, card_w, 42):
            cd.line([(gx, 0), (gx, card_h)], fill=(255, 255, 255, 5), width=1)
        # glow
        card.alpha_composite(radial_glow(card_w, card_h, (card_w // 2, 380), 300, s['accent2'], 0.18))
        # character
        paste_character(card, s['key'], card_w // 2, 610, 430, glow_color=s['accent2'], glow=60)
        cd = ImageDraw.Draw(card)
        # bottom gradient for text
        ov = Image.new('RGBA', (card_w, card_h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for yy in range(470, card_h):
            a = int(235 * (yy - 470) / (card_h - 470))
            od.line([(0, yy), (card_w, yy)], fill=(5, 5, 9, a))
        card.alpha_composite(ov)
        cd = ImageDraw.Draw(card)
        # top label
        cd.rounded_rectangle((20, 20, 132, 52), 16, fill=(0, 0, 0, 90), outline=s['accent'] + (110,))
        text(cd, (76, 36), f'0{i+1}', num(20), s['accent'], anchor='mm')
        # name
        text(cd, (28, 640), s['name'], yahei_b(36), (248, 246, 252))
        text(cd, (30, 690), s['en'], num(15), s['accent'])
        text(cd, (30, 718), s['tag'], yahei(19), (190, 186, 200))
        # palette
        for j, col in enumerate([s['accent'], s['accent2'], (240, 240, 248), (20, 20, 30)]):
            cd.ellipse((30 + j * 30, 758, 46 + j * 30, 774), fill=col, outline=(255, 255, 255, 40))
        # anim tags (wrap)
        tags = s['anims']
        tx, ty = 28, 796
        for tag in tags:
            f = num(13)
            tw = cd.textlength(tag, font=f)
            if tx + tw + 16 > card_w - 28:
                tx = 28; ty += 26
            cd.rounded_rectangle((tx, ty, tx + tw + 14, ty + 21), 10, fill=(255, 255, 255, 10), outline=(255, 255, 255, 28))
            text(cd, (tx + 7, ty + 2), tag, f, (210, 208, 220))
            tx += tw + 20
        bg.alpha_composite(card, (x, top))
    # footer
    text(d, (70, 1044), '素材：希儿_by_做自我就好 · 仅限本地个人使用，不随项目分发', yahei(17), (130, 124, 142))
    save(bg, '05_四皮肤.png')

# ---------------------------------------------------------------- phone
def make_phone():
    W, H = 1000, 1800
    canvas = gradient(W, H, (16, 14, 26), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (500, 600), 650, (80, 120, 220), 0.16))
    d = ImageDraw.Draw(canvas)
    # frame
    rrect(d, (76, 36, 924, 1764), 86, fill=(5, 5, 8), outline=(72, 66, 96), width=2)
    rrect(d, (86, 46, 914, 1754), 78, fill=(9, 9, 14), outline=(120, 112, 150), width=1)
    # side buttons
    d.rounded_rectangle((64, 300, 72, 390), 4, fill=(58, 52, 78))
    d.rounded_rectangle((928, 250, 936, 340), 4, fill=(58, 52, 78))
    d.rounded_rectangle((928, 360, 936, 440), 4, fill=(58, 52, 78))

    SW, SH = 800, 1680
    screen = gradient(SW, SH, (12, 18, 38), (4, 5, 10))
    screen.alpha_composite(radial_glow(SW, SH, (400, 620), 520, (70, 110, 210), 0.24))
    screen.alpha_composite(radial_glow(SW, SH, (150, 1100), 400, (120, 30, 60), 0.10))
    sd = ImageDraw.Draw(screen)
    # subtle stars
    rng = np.random.default_rng(7)
    for _ in range(70):
        x = int(rng.integers(0, SW)); y = int(rng.integers(0, 1000))
        a = int(rng.integers(20, 110))
        sd.ellipse((x, y, x + 2, y + 2), fill=(200, 220, 255, a))
    # character
    paste_character(screen, 'sisheng_lvzhe', 400, 1450, 980, glow_color=(90, 140, 240), glow=100)
    # dark gradient bottom for readability
    ov = np.zeros((SH, SW, 4), dtype=np.uint8)
    ys = np.arange(SH)[:, None]
    alpha = np.clip((ys - 760) / 700.0, 0, 1) ** 1.2 * 215
    ov[:, :, 0] = 4; ov[:, :, 1] = 5; ov[:, :, 2] = 10
    ov[:, :, 3] = np.repeat(alpha.astype(np.uint8), SW, axis=1)
    screen.alpha_composite(Image.fromarray(ov, 'RGBA'))
    sd = ImageDraw.Draw(screen)

    # status bar
    text(sd, (42, 26), '21:48', num(26), (235, 235, 245))
    text(sd, (610, 30), '5G', num(15), (200, 198, 212))
    for i in range(4):
        bh = 5 + i * 4
        sd.rectangle((646 + i * 9, 48 - bh, 652 + i * 9, 48), fill=(200, 206, 224))
    # battery
    sd.rounded_rectangle((704, 28, 752, 48), 4, outline=(200, 206, 224), width=1)
    sd.rectangle((706, 30, 738, 46), fill=(92, 224, 160))
    sd.rectangle((753, 34, 756, 42), fill=(200, 206, 224))
    text(sd, (764, 30), '78%', num(13), (200, 198, 212), anchor='ra')

    # identity capsule
    rrect(sd, (36, 92, 410, 150), 29, fill=(8, 10, 20, 150), outline=(150, 190, 255, 55))
    sd.ellipse((54, 111, 66, 123), fill=(92, 224, 160))
    text(sd, (78, 108), '希儿 · 死生之律者', yahei(23), (238, 240, 250))
    # gear (drawn sliders, avoids missing glyph)
    sd.ellipse((706, 92, 766, 152), fill=(8, 10, 20, 150), outline=(255, 255, 255, 40))
    for i, yy in enumerate((112, 122, 132)):
        sd.line([(722, yy), (750, yy)], fill=(210, 216, 235), width=2)
        sd.ellipse((726 + i * 7, yy - 3, 732 + i * 7, yy + 3), fill=(12, 14, 24), outline=(210, 216, 235))

    # glass overlay (cards / bubble) — draw translucent shapes on a separate layer
    glass = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    # speech bubble
    rrect(gd, (44, 250, 700, 420), 26, fill=(15, 20, 36, 205), outline=(150, 190, 255, 48))
    rrect(gd, (44, 250, 700, 420), 26, outline=(255, 255, 255, 14))
    # data cards
    cards = [('118', '/ 200', '原粹树脂', (143, 184, 255)),
             ('4 / 4', '', '每日委托', (232, 210, 176)),
             ('3', '次', '周本半价', (190, 120, 140))]
    cw, ch, gap = 232, 142, 18
    start = (SW - cw * 3 - gap * 2) // 2
    for i, (v, suf, lab, col) in enumerate(cards):
        x = start + i * (cw + gap); y = 1218
        rrect(gd, (x, y, x + cw, y + ch), 18, fill=(255, 255, 255, 12), outline=(170, 200, 255, 42))
        gd.line([(x + 18, y + 1), (x + cw - 18, y + 1)], fill=(255, 255, 255, 36), width=1)
    # bottom chips
    chips = ['今日建议', '深渊配队', '提醒']
    xs = [120, 310, 500]
    for s, x in zip(chips, xs):
        w = sd.textlength(s, font=yahei(18)) + 40
        rrect(gd, (x - w / 2, 1620, x + w / 2, 1664), 22, fill=(255, 255, 255, 10), outline=(255, 255, 255, 28))
    screen.alpha_composite(glass)
    sd = ImageDraw.Draw(screen)

    text(sd, (70, 274), '今晚深渊刷新。', yahei_b(28), (246, 244, 252))
    text(sd, (70, 318), '要我先看看你的队伍，', yahei(23), (210, 218, 236))
    text(sd, (70, 352), '再决定先打哪一层吗？', yahei(23), (210, 218, 236))
    text(sd, (70, 392), '—— 我会把树脂也一起算进去。', yahei(17), (150, 170, 205))

    # status line
    text(sd, (400, 1108), '在线 · 待机中', yahei(20), (170, 200, 255), anchor='ma')
    text(sd, (400, 1144), '我在。', yahei_b(30), (246, 244, 252), anchor='ma')
    sd.line([(330, 1188), (470, 1188)], fill=(217, 180, 106, 110), width=1)

    # data card text
    for i, (v, suf, lab, col) in enumerate(cards):
        x = start + i * (cw + gap); y = 1218
        text(sd, (x + 22, y + 24), v, num(48), col)
        if suf:
            text(sd, (x + 22 + sd.textlength(v, font=num(48)) + 8, y + 52), suf, yahei(18), (160, 164, 182))
        text(sd, (x + 22, y + 96), lab, yahei(20), (200, 200, 214))

    # voice button
    cx, cy = 400, 1500
    for rr, aa in [(112, 24), (96, 34), (80, 44)]:
        sd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(143, 184, 255, aa), width=2)
    sd.ellipse((cx - 68, cy - 68, cx + 68, cy + 68), fill=(78, 36, 48, 235), outline=(217, 180, 106, 200), width=2)
    sd.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(108, 48, 62, 255), outline=(240, 210, 160, 80), width=1)
    text(sd, (cx, cy - 8), '按住说话', yahei_b(22), (250, 240, 232), anchor='ma')
    text(sd, (cx, cy + 24), 'HOLD  TO  TALK', num(10), (240, 210, 160), anchor='ma')

    # bottom chip text
    for s, x in zip(chips, xs):
        text(sd, (x, 1642), s, yahei(18), (200, 208, 226), anchor='mm')

    # mask screen to rounded corners
    mask = Image.new('L', (SW, SH), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, SW - 1, SH - 1), 66, fill=255)
    screen.putalpha(mask)
    canvas.alpha_composite(screen, (100, 60))
    # notch
    d = ImageDraw.Draw(canvas)
    rrect(d, (380, 52, 620, 82), 15, fill=(3, 3, 5), outline=(40, 38, 54))
    d.ellipse((470, 60, 486, 76), fill=(16, 16, 22), outline=(48, 44, 62))
    d.ellipse((530, 60, 546, 76), fill=(16, 16, 22), outline=(48, 44, 62))
    text(d, (500, 68), 'SEELE  AGEST', num(11), (130, 126, 146), anchor='ma')
    # floor shadow
    sh = Image.new('RGBA', (W, 120), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh)
    shd.ellipse((120, 20, 880, 100), fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(sh, (0, 1730))
    save(canvas, '03_手机端.png')

# ---------------------------------------------------------------- watch
def make_watch():
    W, H = 1200, 900
    canvas = gradient(W, H, (18, 16, 30), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (560, 430), 520, (80, 120, 220), 0.20))
    d = ImageDraw.Draw(canvas)
    # strap
    for x0, x1, y0, y1 in [(486, 714, 40, 230), (486, 714, 690, 880)]:
        rrect(d, (x0, y0, x1, y1), 30, fill=(24, 21, 34), outline=(54, 48, 70))
        for yy in range(y0 + 20, y1 - 10, 26):
            d.line([(x0 + 24, yy), (x1 - 24, yy)], fill=(255, 255, 255, 10), width=1)
    # body shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sh)
    shd.rounded_rectangle((410, 180, 790, 750), 90, fill=(0, 0, 0, 180))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    canvas.alpha_composite(sh)
    # body
    rrect(d, (420, 160, 780, 740), 92, fill=(10, 10, 16), outline=(96, 90, 120), width=2)
    rrect(d, (432, 172, 768, 728), 82, fill=(18, 16, 26), outline=(150, 144, 170), width=1)
    # screen
    SW, SH = 320, 500
    screen = gradient(SW, SH, (12, 20, 40), (4, 5, 10))
    screen.alpha_composite(radial_glow(SW, SH, (160, 250), 220, (70, 110, 210), 0.28))
    sd = ImageDraw.Draw(screen)
    text(sd, (18, 14), '21:48', num(58), (244, 244, 252))
    text(sd, (20, 80), '11.17  MON', num(12), (180, 190, 215))
    sd.ellipse((SW - 42, 18, SW - 30, 30), fill=(92, 224, 160))
    text(sd, (SW - 50, 16), '78%', num(10), (210, 218, 235), anchor='ra')
    # resin ring
    bbox = (92, 118, 228, 254)
    sd.arc(bbox, 0, 360, fill=(255, 255, 255, 18), width=5)
    sd.arc(bbox, -90, -90 + 360 * 118 / 200, fill=(143, 184, 255), width=5)
    paste_character(screen, 'sisheng_lvzhe', 160, 246, 120, glow_color=(90, 140, 240), glow=28)
    text(sd, (160, 272), '118', num(42), (244, 244, 252), anchor='ma')
    text(sd, (160, 316), '/ 200 树脂', yahei(13), (168, 176, 200), anchor='ma')
    # voice pill
    rrect(sd, (42, 350, 278, 404), 27, fill=(78, 36, 48, 230), outline=(217, 180, 106, 180))
    text(sd, (160, 377), '按住说话', yahei_b(18), (250, 240, 232), anchor='mm')
    # bottom status
    text(sd, (160, 430), '在线 · 待机中', yahei(12), (150, 190, 255), anchor='ma')
    text(sd, (160, 456), '希儿在。', yahei(13), (210, 214, 228), anchor='ma')
    # mask
    mask = Image.new('L', (SW, SH), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, SW - 1, SH - 1), 52, fill=255)
    screen.putalpha(mask)
    canvas.alpha_composite(screen, (440, 200))
    # screen border
    d = ImageDraw.Draw(canvas)
    rrect(d, (436, 196, 764, 704), 56, outline=(170, 200, 255, 55), width=1)
    # crown
    d.rounded_rectangle((774, 330, 790, 390), 6, fill=(70, 64, 90), outline=(150, 144, 170))
    d.rounded_rectangle((778, 342, 786, 378), 4, fill=(30, 28, 40))
    # labels
    labels = [('ESP32-S3R8', '双核 240MHz · 8MB PSRAM', 850, 250, (143, 184, 255)),
              ('1.69"  240 × 280', '常亮显示 · 电容触摸', 850, 360, (232, 210, 176)),
              ('500mAh / 24h', 'BLE 5.0 · 震动 · 麦克风', 850, 470, (190, 120, 140)),
              ('2 : 8', '手表在场 / 手机思考', 850, 580, (200, 210, 230))]
    for t1, t2, x, y, col in labels:
        d.ellipse((x, y + 8, x + 8, y + 16), fill=col)
        text(d, (x + 20, y - 4), t1, yahei_b(22), (238, 236, 246))
        text(d, (x + 20, y + 28), t2, yahei(15), (150, 148, 168))
    # left callout
    d.line([(300, 300), (420, 300)], fill=(180, 200, 240, 80), width=1)
    text(d, (288, 278), '在场层', yahei_b(20), (210, 220, 240), anchor='ra')
    text(d, (288, 306), '唤醒 · 触摸 · 震动', yahei(13), (150, 148, 168), anchor='ra')
    save(canvas, '04_手表端.png')

# ---------------------------------------------------------------- architecture
def box(d, xy, wh, title, subtitle, color, lines, tag=None):
    x, y = xy; w, h = wh
    rrect(d, (x, y, x + w, y + h), 22, fill=(18, 16, 28, 225), outline=color + (90,), width=1)
    rrect(d, (x, y, x + w, y + 8), 6, fill=color + (180,))
    text(d, (x + 24, y + 26), title, yahei_b(26), (244, 242, 250))
    text(d, (x + 24, y + 64), subtitle, yahei(16), color)
    if tag:
        tw = d.textlength(tag, font=num(12)) + 18
        rrect(d, (x + w - tw - 20, y + 24, x + w - 20, y + 48), 12, fill=color + (28,), outline=color + (80,))
        text(d, (x + w - tw - 11, y + 30), tag, num(12), color)
    yy = y + 102
    for line in lines:
        d.ellipse((x + 26, yy + 9, x + 32, yy + 15), fill=color)
        text(d, (x + 42, yy), line, yahei(17), (200, 200, 214))
        yy += 32

def make_architecture():
    W, H = 1920, 1080
    canvas = gradient(W, H, (13, 11, 22), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (900, 420), 900, (80, 110, 200), 0.12))
    d = ImageDraw.Draw(canvas)
    text(d, (70, 48), '系统架构 · 三体一端', yahei_b(48), (242, 238, 246))
    text(d, (72, 112), '手表负责“在场”，手机负责“思考”，PC 负责“看见”，云端负责“推理”。', yahei(22), (160, 154, 172))
    text(d, (W - 70, 56), 'SEELE  AGEST  /  SYSTEM  MAP', num(18), (190, 170, 130), anchor='ra')

    box(d, (70, 210), (300, 560), 'ESP32-S3 手表', '在场层 · 20%', ICE,
        ['1.69" 240×280 常亮', '唤醒词 / VAD / 触摸', 'IMU / 震动 / 通知', '缓存状态 / 精灵动画', 'BLE 5.0 · OTA'], 'WATCH')
    box(d, (440, 180), (560, 640), '华为 Nova 3e · 希儿 Agest', '思考层 · 80%', (180, 160, 220),
        ['Spine 4.1 实时渲染', 'ASR + GPT-SoVITS', 'Agent 编排 / 工具调用', '记忆 / 日程 / 提醒', '相机 OCR / 多模态', '米游社连接器 / BLE 主机'], 'PHONE')
    box(d, (1070, 190), (360, 280), 'PC 游戏桥', '观察层', GOLD,
        ['BetterGI Webhook', '截图 / OCR / 事件流'], 'PC')
    box(d, (1070, 520), (360, 300), '米游社 / HoYoLAB', '账号层', (190, 120, 140),
        ['扫码登录 / Cookie 保险箱', '便笺 / 签到 / 攻略'], 'ACCOUNT')
    box(d, (1500, 190), (350, 630), 'DeepSeek API', '推理层', (120, 180, 230),
        ['deepseek-flash', '视觉 / 工具调用 / 1M', 'deepseek-v4-pro（深推理）', 'ASR / TTS 兜底', '更新 / 配置 / 审计'], 'CLOUD')

    # arrows
    arrow(d, (370, 470), (440, 470), ICE + (190,), 2)
    text(d, (405, 440), 'BLE', num(12), (170, 190, 220), anchor='ma')
    arrow(d, (1000, 400), (1070, 330), (217, 180, 106, 190), 2)
    text(d, (1035, 350), 'LAN', num(12), (200, 180, 140), anchor='ma')
    arrow(d, (1000, 620), (1070, 670), (190, 120, 140, 190), 2)
    text(d, (1035, 660), 'HTTPS', num(12), (200, 150, 160), anchor='ma')
    arrow(d, (1000, 170), (1500, 170), (120, 180, 230, 170), 2, dash=8)
    text(d, (1250, 142), 'HTTPS / SSE / WSS', num(12), (150, 180, 220), anchor='ma')
    # bottom modes
    rrect(d, (70, 862, 1850, 1000), 24, fill=(16, 14, 26, 230), outline=(180, 160, 120, 45))
    text(d, (100, 888), '运行模式', yahei_b(20), (230, 220, 200))
    modes = [('ONLINE', '完整 Agent · 云推理 · 实时语音', (92, 224, 160)),
             ('DEGRADED', '本地 ASR/TTS · 缓存数据 · 无云', (232, 210, 176)),
             ('PET', '断网桌宠 · 本地意图 · 缓存语音', (190, 120, 140))]
    xx = 330
    for name, desc, col in modes:
        d.ellipse((xx, 916, xx + 10, 926), fill=col)
        text(d, (xx + 20, 908), name, num(15), col)
        text(d, (xx + 20, 934), desc, yahei(16), (190, 190, 204))
        xx += 500
    text(d, (100, 1028), '实线：主链路   虚线：按需 / 可替换   所有账号凭据只留在本地。', yahei(15), (140, 134, 152))
    save(canvas, '01_系统架构.png')

# ---------------------------------------------------------------- flow
def make_flow():
    W, H = 1920, 1080
    canvas = gradient(W, H, (13, 11, 22), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (960, 440), 900, (80, 110, 200), 0.10))
    d = ImageDraw.Draw(canvas)
    text(d, (70, 44), '一次语音请求 · 在线与离线', yahei_b(46), (242, 238, 246))
    text(d, (72, 108), '从“叫一声希儿”到“她开口”，中间发生了什么。', yahei(21), (160, 154, 172))
    lanes = [('你', 120, (230, 220, 200)), ('手表', 420, ICE), ('手机', 780, (180, 160, 220)),
             ('DeepSeek', 1140, (120, 180, 230)), ('PC / 米游社', 1500, GOLD)]
    top, bottom = 210, 820
    for name, x, col in lanes:
        text(d, (x, 170), name, yahei_b(20), col, anchor='ma')
        d.line([(x, top), (x, bottom)], fill=(255, 255, 255, 26), width=1)
        d.ellipse((x - 4, top - 4, x + 4, top + 4), fill=col)
    # step helper
    def step(n, y, x1, x2, label, col=(190, 200, 220), dash=None):
        d.ellipse((x1 - 10, y - 10, x1 + 10, y + 10), fill=(16, 14, 26), outline=col, width=1)
        text(d, (x1, y), str(n), num(11), col, anchor='mm')
        arrow(d, (x1 + 12, y), (x2 - 12, y), col + (190,), 2, dash=dash)
        mid = (x1 + x2) / 2
        text(d, (mid, y - 30), label, yahei(16), (205, 205, 220), anchor='ma')
    step(1, 270, 120, 420, '“希儿，今晚树脂怎么用？”', (230, 220, 200))
    step(2, 340, 420, 780, '唤醒 + 意图（BLE）', ICE)
    step(3, 410, 780, 1140, 'ASR + 上下文 + 工具', (180, 160, 220))
    step(4, 480, 780, 1500, '拉取树脂 / 委托 / BetterGI', GOLD, dash=6)
    step(5, 550, 1500, 780, '结构化游戏状态', GOLD, dash=6)
    step(6, 620, 1140, 780, '工具调用 / 回答 token', (120, 180, 230))
    # local render loop on phone
    d.ellipse((770, 680, 790, 700), fill=(16, 14, 26), outline=(180, 160, 220), width=1)
    text(d, (780, 690), '7', num(11), (180, 160, 220), anchor='mm')
    d.arc((770, 640, 900, 735), 270, 90, fill=(180, 160, 220, 190), width=2)
    arrow(d, (900, 687), (792, 687), (180, 160, 220, 190), 2)
    text(d, (845, 620), 'TTS + Spine + 字幕', yahei(16), (205, 205, 220), anchor='ma')
    step(8, 760, 780, 120, '语音 + 动画 + 震动', (230, 220, 200))
    # self-step note for 7
    d.arc((730, 660, 830, 720), 200, 340, fill=(180, 160, 220, 180), width=2)
    # offline
    rrect(d, (70, 862, 1850, 990), 22, fill=(20, 12, 18, 230), outline=(190, 120, 140, 55))
    text(d, (100, 886), '断网', yahei_b(22), (220, 130, 150))
    text(d, (190, 888), '→', yahei(22), (190, 120, 140))
    text(d, (240, 886), 'PET 桌宠模式：本地意图分类 + 200~400 条缓存语音 + 预渲染动作；不编造游戏数据。', yahei(18), (220, 200, 210))
    text(d, (100, 930), '恢复网络后：补发事件、总结错过的通知、回到在线 Agent；不重复播报。', yahei(16), (160, 150, 168))
    text(d, (100, 1024), '目标：在线首字 < 1.5s，首音 < 3.5s（p50）；离线缓存应答 < 1s。', yahei(15), (140, 134, 152))
    save(canvas, '02_交互流程.png')

# ---------------------------------------------------------------- doc portrait diagrams
def doc_box(d, xy, wh, title, sub, color, lines, tag=None):
    x, y = xy; w, h = wh
    rrect(d, (x, y, x + w, y + h), 22, fill=(18, 16, 28, 235), outline=color + (95,), width=1)
    rrect(d, (x, y, x + w, y + 7), 6, fill=color + (190,))
    text(d, (x + 26, y + 22), title, yahei_b(30), (246, 244, 252))
    text(d, (x + 26, y + 62), sub, yahei(18), color)
    if tag:
        tw = d.textlength(tag, font=num(14)) + 20
        rrect(d, (x + w - tw - 22, y + 22, x + w - 22, y + 50), 13, fill=color + (30,), outline=color + (85,))
        text(d, (x + w - tw - 12, y + 29), tag, num(14), color)
    yy = y + 100
    for line in lines:
        d.ellipse((x + 28, yy + 9, x + 35, yy + 16), fill=color)
        text(d, (x + 46, yy), line, yahei(19), (204, 204, 218))
        yy += 34

def make_doc_architecture():
    W, H = 1200, 1600
    canvas = gradient(W, H, (13, 11, 22), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (600, 600), 800, (80, 110, 200), 0.12))
    d = ImageDraw.Draw(canvas)
    text(d, (60, 46), '系统架构 · 阅读版', yahei_b(42), (242, 238, 246))
    text(d, (62, 104), '手表在场，手机思考，PC 看见，云端推理。', yahei(21), (160, 154, 172))
    text(d, (W - 60, 52), 'SEELE  AGEST', num(16), (190, 170, 130), anchor='ra')

    doc_box(d, (70, 160), (1060, 165), 'ESP32-S3 手表', '在场层 · 20%', ICE,
            ['唤醒 / VAD / 触摸 / IMU / 震动 / 表盘 · 500 mAh · BLE 5.0'], 'WATCH')
    # arrow
    arrow(d, (600, 325), (600, 405), ICE + (180,), 3)
    text(d, (618, 350), 'BLE 5.0', num(14), (170, 195, 230))

    doc_box(d, (70, 405), (1060, 300), '华为 Nova 3e · 希儿 Agest', '思考层 · 80%', (180, 160, 220),
            ['Spine 4.1 渲染 · ASR · GPT-SoVITS · Agent 编排',
             '记忆 / 工具 / 米游社连接器 / BetterGI 客户端 · Kiosk 常驻'], 'PHONE')
    # three arrows down
    for x, label, col in [(250, 'LAN / WS', GOLD), (600, 'HTTPS', (120, 180, 230)), (950, 'HTTPS', (190, 120, 140))]:
        arrow(d, (x, 705), (x, 790), col + (180,), 3)
        text(d, (x + 16, 730), label, num(13), col)

    doc_box(d, (70, 790), (330, 230), 'PC 游戏桥', '观察层', GOLD,
            ['BetterGI Webhook', '截图 / OCR', '事件流'], 'PC')
    doc_box(d, (435, 790), (330, 230), 'DeepSeek API', '推理层', (120, 180, 230),
            ['deepseek-flash', '视觉 / 工具 / 1M', 'deepseek-v4-pro'], 'CLOUD')
    doc_box(d, (800, 790), (330, 230), '米游社', 'HoYoLAB · 账号层', (190, 120, 140),
            ['扫码登录', 'Cookie 保险箱', '便笺 / 签到'], 'ACCOUNT')

    # bottom mode strip
    rrect(d, (70, 1090, 1130, 1340), 24, fill=(16, 14, 26, 235), outline=(180, 160, 120, 50))
    text(d, (100, 1118), '三种运行模式', yahei_b(24), (230, 220, 200))
    modes = [('ONLINE', '完整 Agent · 云推理 · 实时语音', (92, 224, 160)),
             ('DEGRADED', '本地 ASR/TTS · 缓存 · 无云', (232, 210, 176)),
             ('PET', '断网桌宠 · 缓存语音 · 预渲染', (190, 120, 140))]
    yy = 1165
    for name, desc, col in modes:
        d.ellipse((100, yy + 8, 112, yy + 20), fill=col)
        text(d, (126, yy), name, num(16), col)
        text(d, (126 + d.textlength(name, font=num(16)) + 22, yy + 2), desc, yahei(17), (198, 198, 212))
        yy += 46
    text(d, (100, 1372), '数据边界：账号 Cookie 只留在手机本地；语音默认不上传；更新全部签名校验。', yahei(16), (145, 140, 160))
    save(canvas, '01b_系统架构_阅读版.png')

def make_doc_flow():
    W, H = 1200, 1600
    canvas = gradient(W, H, (13, 11, 22), (5, 5, 9))
    canvas.alpha_composite(radial_glow(W, H, (600, 500), 850, (80, 110, 200), 0.10))
    d = ImageDraw.Draw(canvas)
    text(d, (60, 44), '一次语音请求 · 阅读版', yahei_b(42), (242, 238, 246))
    text(d, (62, 102), '从叫一声“希儿”，到她开口。', yahei(21), (160, 154, 172))

    steps = [
        ('你', '“希儿，今晚树脂怎么用？”', (230, 220, 200)),
        ('手表', '唤醒 / VAD；把开始、结束、意图通过 BLE 给手机', ICE),
        ('手机', 'ASR 转写；组装时间、UID、树脂、委托、BetterGI 状态', (180, 160, 220)),
        ('PC / 米游社', '拉取便笺、委托、最近事件与截图', GOLD),
        ('手机', '把问题 + 上下文 + 工具列表发给 DeepSeek Flash', (180, 160, 220)),
        ('DeepSeek', '决定直接回答，或调用工具；返回 token', (120, 180, 230)),
        ('手机', '按句切分 → GPT-SoVITS → AudioTrack；Spine 口型/动作', (180, 160, 220)),
        ('手机 → 你', '语音 + 字幕 + 动画；手表同步震动', (230, 220, 200)),
    ]
    y0 = 190
    for i, (who, desc, col) in enumerate(steps):
        y = y0 + i * 122
        d.ellipse((74, y - 4, 118, y + 40), fill=(18, 16, 28), outline=col, width=2)
        text(d, (96, y + 18), str(i + 1), num(20), col, anchor='mm')
        text(d, (140, y + 2), who, yahei_b(22), col)
        text(d, (300, y + 2), desc, yahei(19), (208, 208, 222))
        if i < len(steps) - 1:
            d.line([(96, y + 44), (96, y + 112)], fill=(255, 255, 255, 32), width=2)
    # offline box
    rrect(d, (70, 1210, 1130, 1400), 24, fill=(20, 12, 18, 235), outline=(190, 120, 140, 60))
    text(d, (100, 1236), '断网 → PET 桌宠', yahei_b(24), (220, 130, 150))
    text(d, (100, 1278), '本地意图分类 + 200~400 条缓存语音 + 预渲染动作；', yahei(18), (224, 204, 214))
    text(d, (100, 1310), '只报“上次已知”，不编造实时数据；恢复后补事件、不重复播报。', yahei(18), (224, 204, 214))
    text(d, (100, 1480), '目标：在线首字 < 1.5 s，首音 < 4 s（p50）；离线缓存应答 < 1 s。', yahei(16), (145, 140, 160))
    save(canvas, '02b_交互流程_阅读版.png')

def make_doc_skins():
    W, H = 1200, 1600
    bg = gradient(W, H, (14, 12, 24), (5, 5, 9))
    bg.alpha_composite(radial_glow(W, H, (600, 700), 800, (80, 100, 200), 0.10))
    d = ImageDraw.Draw(bg)
    text(d, (60, 42), '四套 Q 版 Spine · 阅读版', yahei_b(38), (242, 238, 246))
    text(d, (62, 98), '同一段记忆，不同的语气与动作。', yahei(20), (160, 154, 172))
    cw, ch = 520, 660
    positions = [(60, 160), (620, 160), (60, 820), (620, 820)]
    for i, s in enumerate(SKINS):
        x, y = positions[i]
        card = gradient(cw, ch, s['bg1'], s['bg2'])
        cd = ImageDraw.Draw(card)
        card.alpha_composite(radial_glow(cw, ch, (cw // 2, 270), 260, s['accent2'], 0.20))
        paste_character(card, s['key'], cw // 2, 470, 360, glow_color=s['accent2'], glow=45)
        cd = ImageDraw.Draw(card)
        ov = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for yy in range(390, ch):
            a = int(235 * (yy - 390) / (ch - 390))
            od.line([(0, yy), (cw, yy)], fill=(5, 5, 9, a))
        card.alpha_composite(ov)
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((18, 18, 104, 46), 14, fill=(0, 0, 0, 90), outline=s['accent'] + (110,))
        text(cd, (61, 32), f'0{i+1}', num(18), s['accent'], anchor='mm')
        text(cd, (26, 500), s['name'], yahei_b(30), (248, 246, 252))
        text(cd, (28, 542), s['en'], num(13), s['accent'])
        text(cd, (28, 566), s['tag'], yahei(17), (196, 192, 206))
        for j, col in enumerate([s['accent'], s['accent2'], (240, 240, 248)]):
            cd.ellipse((28 + j * 26, 596, 42 + j * 26, 610), fill=col, outline=(255, 255, 255, 40))
        tx, ty = 26, 620
        for tag in s['anims']:
            f = num(11)
            tw = cd.textlength(tag, font=f)
            if tx + tw + 14 > cw - 24:
                tx = 26; ty += 22
            cd.rounded_rectangle((tx, ty, tx + tw + 12, ty + 18), 9, fill=(255, 255, 255, 10), outline=(255, 255, 255, 28))
            text(cd, (tx + 6, ty + 1), tag, f, (210, 208, 220))
            tx += tw + 16
        bg.alpha_composite(card, (x, y))
    text(d, (60, 1500), 'Spine 4.1.24 · PMA · 30 fps · 1024 图集 · 素材仅限本地个人使用', yahei(15), (140, 134, 152))
    save(bg, '05b_四皮肤_阅读版.png')

if __name__ == '__main__':
    make_cover()
    make_skins()
    make_phone()
    make_watch()
    make_architecture()
    make_flow()
    make_doc_architecture()
    make_doc_flow()
    make_doc_skins()

