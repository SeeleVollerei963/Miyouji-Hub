"""图标资源：从手机端图标 PNG 生成 1:1 复用的 .ico（首次运行时缓存到 assets/）。"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

HUB_DIR = Path(__file__).resolve().parent.parent
ASSETS = HUB_DIR / "assets"
ANDROID_RES = HUB_DIR.parent / "android" / "app" / "src" / "main" / "res"
# 优先 1:1 复用手机端 App 图标（launcher），其次退回手机端插画主图
CANDIDATES = [
    ANDROID_RES / "mipmap-xxxhdpi" / "ic_launcher.png",
    ANDROID_RES / "mipmap-xxhdpi" / "ic_launcher.png",
    ANDROID_RES / "mipmap-xhdpi" / "ic_launcher.png",
    HUB_DIR.parent / "docs" / "icon_miyu_master.png",
]


def _square(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def ensure_icon() -> Path | None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    ico = ASSETS / "miyouji.ico"
    if ico.exists() and ico.stat().st_size > 0:
        return ico
    src = next((p for p in CANDIDATES if p.exists()), None)
    if src is None:
        return None
    try:
        img = _square(Image.open(src))
        img.save(
            ico,
            format="ICO",
            sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
        )
        return ico
    except Exception:
        return None
