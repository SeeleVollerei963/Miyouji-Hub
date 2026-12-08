from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path

root = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main\res")
head_path = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\theme\icon_head.png")
head = Image.open(head_path).convert("RGBA")

W = 512
BG_TOP = (18, 10, 26)
BG_BOTTOM = (5, 7, 13)
GLOW = (156, 203, 255)
RED = (214, 74, 103)
LAV = (201, 184, 255)

def gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b, 255)
    return img

def make_master():
    img = gradient((W, W), BG_TOP, BG_BOTTOM)
    # pale-blue top glow
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((40, -180, 480, 260), fill=(*GLOW, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, glow)
    # crimson bottom glow
    glow2 = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(glow2)
    gd2.ellipse((260, 360, 560, 620), fill=(*RED, 75))
    glow2 = glow2.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, glow2)

    # circular portrait
    circle_size = 430
    portrait = head.resize((circle_size, circle_size), Image.LANCZOS)
    mask = Image.new("L", (circle_size, circle_size), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((0, 0, circle_size - 1, circle_size - 1), fill=255)
    portrait.putalpha(mask)
    pos = ((W - circle_size) // 2, (W - circle_size) // 2)
    img.alpha_composite(portrait, pos)

    d = ImageDraw.Draw(img)
    box = (pos[0] - 5, pos[1] - 5, pos[0] + circle_size + 5, pos[1] + circle_size + 5)
    d.ellipse(box, outline=(*LAV, 255), width=5)
    box2 = (pos[0] - 12, pos[1] - 12, pos[0] + circle_size + 12, pos[1] + circle_size + 12)
    d.ellipse(box2, outline=(*RED, 200), width=3)
    return img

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

master = make_master()
out = root / "theme"
out.mkdir(parents=True, exist_ok=True)
master.save(out / "icon_master.png")
rounded(master, 96).save(out / "icon_square.png")
circular(master).save(out / "icon_round.png")

# adaptive foreground: transparent, portrait + rings only
fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
portrait = head.resize((360, 360), Image.LANCZOS)
mask = Image.new("L", (360, 360), 0)
ImageDraw.Draw(mask).ellipse((0, 0, 359, 359), fill=255)
portrait.putalpha(mask)
fg.alpha_composite(portrait, ((432 - 360) // 2, (432 - 360) // 2))
d = ImageDraw.Draw(fg)
d.ellipse((31, 31, 401, 401), outline=(*LAV, 255), width=4)
d.ellipse((23, 23, 409, 409), outline=(*RED, 210), width=3)

# write mipmaps
legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for bucket, size in legacy.items():
    d = root / f"mipmap-{bucket}"
    d.mkdir(parents=True, exist_ok=True)
    rounded(master, 96).resize((size, size), Image.LANCZOS).save(d / "ic_launcher.png")
    circular(master).resize((size, size), Image.LANCZOS).save(d / "ic_launcher_round.png")

fg_dir = root / "mipmap-xxxhdpi"
fg_dir.mkdir(parents=True, exist_ok=True)
fg.save(fg_dir / "ic_launcher_foreground.png")
print("icons generated")
