"""生成 Inno Setup 安装向导素材：赛博黑底横幅 + 小图标。"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "installer"
OUT.mkdir(exist_ok=True)

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]


def font(size: int) -> ImageFont.FreeTypeFont:
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            try:
                return ImageFont.truetype(f, size)
            except OSError:
                continue
    return ImageFont.load_default()


def banner(width=900, height=600) -> Image.Image:
    img = Image.new("RGB", (width, height), (5, 6, 10))
    d = ImageDraw.Draw(img)
    # 渐变底色
    for y in range(height):
        t = y / height
        r = int(6 + 9 * t)
        g = int(8 + 4 * t)
        b = int(14 + 18 * (1 - t))
        d.line([(0, y), (width, y)], fill=(r, g, b))
    # 赛博网格
    step = 36
    for x in range(0, width, step):
        d.line([(x, 0), (x, height)], fill=(18, 40, 58))
    for y in range(0, height, step):
        d.line([(0, y), (width, y)], fill=(18, 40, 58))
    # 霓虹光带
    for i, (x0, color) in enumerate(((120, (255, 124, 178)), (640, (86, 200, 255)))):
        d.line([(x0, 0), (x0 - 180, height)], fill=color, width=3)
    d.line([(0, 470), (width, 470)], fill=(255, 124, 178), width=2)
    # 底部品牌字
    f_title = font(64)
    f_sub = font(22)
    d.text((60, 492), "米游姬中枢", font=f_title, fill=(255, 246, 250))
    d.text((64, 566), "MIYOUJI HUB · 局域网数据路由器", font=f_sub, fill=(150, 160, 180))
    # 右下角小徽记（复用手机图标）
    ic = ASSETS / "miyouji.ico"
    if ic.exists():
        try:
            logo = Image.open(ic).convert("RGBA").resize((120, 120), Image.LANCZOS)
            img.paste(logo, (width - 160, height - 150), logo)
        except Exception:
            pass
    return img


def small_icon(size=55) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ic = ASSETS / "miyouji.ico"
    if ic.exists():
        logo = Image.open(ic).convert("RGBA").resize((size, size), Image.LANCZOS)
        img.alpha_composite(logo)
    return img


if __name__ == "__main__":
    banner().save(OUT / "installer_banner.bmp", "BMP")
    small_icon().save(OUT / "wizard_small.bmp", "BMP")
    print("assets ok", OUT)
