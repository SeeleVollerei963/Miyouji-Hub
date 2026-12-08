from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
src = base / "theme/refs/halloween_seele.png"
root = base / "android/app/src/main/res"

im = Image.open(src).convert("RGBA")
# 去掉外部白底，保留白裙内部（从四角泛洪）
for pt in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
    ImageDraw.floodfill(im, pt, (255, 255, 255, 0), thresh=22)
# 去掉残留半透明白边
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if a > 0 and r > 246 and g > 246 and b > 246:
            px[x, y] = (r, g, b, 0)

bbox = im.getbbox()
im = im.crop(bbox)
print("cropped", im.size)

W = 512
BG_TOP = (18, 12, 28)
BG_BOTTOM = (5, 7, 13)
ICE = (156, 203, 255)
RED = (214, 74, 103)
ORANGE = (232, 150, 55)

def gradient(size):
    img = Image.new("RGBA", size)
    px = img.load()
    for y in range(size[1]):
        t = y / (size[1] - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        for x in range(size[0]):
            px[x, y] = (r, g, b, 255)
    return img

def fit(img, max_w, max_h):
    ratio = min(max_w / img.width, max_h / img.height)
    return img.resize((max(1, int(img.width * ratio)), max(1, int(img.height * ratio))), Image.LANCZOS)

def master():
    canvas = gradient((W, W))
    # 冰蓝 + 橙色的柔光
    for color, box, alpha in [
        (ICE, (10, -150, 500, 260), 70),
        (ORANGE, (300, 350, 560, 620), 55),
        (RED, (0, 420, 220, 620), 40),
    ]:
        glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse(box, fill=(*color, alpha))
        canvas = Image.alpha_composite(canvas, glow.filter(ImageFilter.GaussianBlur(60)))
    art = fit(im, 440, 450)
    x = (W - art.width) // 2
    y = (W - art.height) // 2 + 12
    # 柔和投影
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    mask = art.split()[-1].point(lambda a: int(a * 0.55))
    sh = Image.new("RGBA", art.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), (0, 0), mask)
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    canvas.alpha_composite(sh, (x + 6, y + 10))
    canvas.alpha_composite(art, (x, y))
    return canvas

def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius=radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def circular(img):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.size[0] - 1, img.size[1] - 1), fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

m = master()
icons = base / "theme/icons"
icons.mkdir(parents=True, exist_ok=True)
m.save(icons / "icon_halloween_master.png")
rounded(m, 96).save(icons / "icon_halloween_square.png")
circular(m).save(icons / "icon_halloween_round.png")

legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for bucket, size in legacy.items():
    d = root / f"mipmap-{bucket}"
    d.mkdir(parents=True, exist_ok=True)
    rounded(m, 96).resize((size, size), Image.LANCZOS).save(d / "ic_launcher.png")
    circular(m).resize((size, size), Image.LANCZOS).save(d / "ic_launcher_round.png")

fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
art = fit(im, 345, 360)
fg.alpha_composite(art, ((432 - art.width) // 2, (432 - art.height) // 2 + 10))
fg.save(root / "mipmap-xxxhdpi/ic_launcher_foreground.png")
print("halloween icons generated")
