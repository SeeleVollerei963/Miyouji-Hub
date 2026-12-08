"""把用户提供的背景图套进表盘，生成 410x502 静态预览。
用法: python tools/bg_preview.py <bg1> <bg2>
输出: docs/watch-bg-preview.png
"""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import watch_mock as wm


def make(bg_path):
    return wm.home("yusheng", bg_path).convert("RGB")


def main():
    bg1, bg2 = sys.argv[1], sys.argv[2]
    s1, s2 = make(bg1), make(bg2)
    gap, pad, cap = 26, 26, 34
    out = Image.new("RGB", (pad * 2 + wm.W * 2 + gap, wm.H + cap + pad * 2), (3, 4, 8))
    out.paste(s1, (pad, pad))
    out.paste(s2, (pad + wm.W + gap, pad))
    d = ImageDraw.Draw(out)
    for i, t in enumerate(["背景 01 · 静态预览", "背景 02 · 静态预览"]):
        d.text((pad + i * (wm.W + gap) + wm.W // 2, pad + wm.H + 10), t,
               font=wm.font(13), fill=(150, 156, 180), anchor="ma")
    path = os.path.join(os.path.dirname(__file__), "..", "docs", "watch-bg-preview.png")
    out.save(os.path.abspath(path))
    print(out.size)


if __name__ == "__main__":
    main()
