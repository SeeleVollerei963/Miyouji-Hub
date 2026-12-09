from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
W, H = 620, 340
img = Image.new('RGB', (W, H), (10, 10, 12))
d = ImageDraw.Draw(img)
for x in range(0, W, 34):
    d.line([(x, 0), (x, H)], fill=(20, 20, 26))
for y in range(0, H, 34):
    d.line([(0, y), (W, y)], fill=(20, 20, 26))
d.line([(0, 210), (W, 252)], fill=(244, 114, 182), width=2)
d.line([(0, 258), (W, 300)], fill=(56, 189, 248), width=1)
font = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 46)
small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 17)
d.text((46, 92), '米游姬中枢', font=font, fill=(245, 245, 247))
d.text((48, 154), 'MIYOUJI HUB  ·  正在启动局域网数据路由器', font=small, fill=(160, 160, 170))
Path(__file__).resolve().parent.mkdir(exist_ok=True)
img.save(Path(__file__).resolve().parent / 'splash.png')
print('splash generated')
