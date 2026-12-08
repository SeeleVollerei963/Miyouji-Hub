"""四套 Q 版皮肤的像素小人概念图。输出 docs/watch-skins-mock.png"""
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from watch_mock import chibi, font, PAL

SKINS = [
    ("yusheng", "愈生佑翎", "温柔 · 治愈 · 爱操心", "idle / walk / wave / cheer"),
    ("bishi", "彼岸双生 · 白希", "清冷 · 克制 · 偶尔毒舌", "idle / think / clap / transport"),
    ("sizhi", "死之律者", "锋利 · 危险 · 护短", "idle / claws / wave"),
    ("sisheng", "死生之律者", "沉静 · 辽阔 · 可靠", "idle / aerobics / meditation"),
]

PW, PH = 300, 400
out = Image.new("RGB", (PW * 4 + 20 * 5, PH + 40), (5, 6, 10))
d = ImageDraw.Draw(out)
for i, (key, name, desc, tags) in enumerate(SKINS):
    x = 20 + i * (PW + 20)
    d.rounded_rectangle((x, 20, x + PW, 20 + PH), radius=18, fill=(14, 16, 24),
                        outline=(40, 46, 66), width=1)
    c = chibi(key, 2)
    out.paste(c, (x + (PW - 192) // 2, 44), c)
    d.text((x + PW // 2, 300), name, font=font(19, True), fill=(232, 236, 255), anchor="ma")
    d.text((x + PW // 2, 328), desc, font=font(11), fill=(138, 144, 168), anchor="ma")
    # palette
    p = PAL[key]
    for j, col in enumerate([p["hair"], p["hi"], p["eye"], p["dress"], p["dress2"], p["accent"]]):
        d.ellipse((x + 42 + j * 36, 348, x + 58 + j * 36, 364), fill=col, outline=(60, 66, 90))
    d.text((x + PW // 2, 382), tags, font=font(10), fill=(110, 118, 140), anchor="ma")

out.save(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "watch-skins-mock.png")))
print(out.size)
