from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

base = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\screenshots")
items = [
    ("cur1.png", "愈生佑翎"),
    ("cur2.png", "彼岸双生·白希"),
    ("cur3.png", "死之律者"),
    ("size4.png", "死生之律者"),
]
cell = 420
label_h = 38
pad = 18
row_h = cell + label_h
canvas = Image.new("RGB", (cell * 2 + pad * 3, row_h * 2 + pad * 3), (6, 8, 15))
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)
except Exception:
    font = ImageFont.load_default()

for i, (name, label) in enumerate(items):
    im = Image.open(base / name).convert("RGB")
    crop = im.crop((1396, 0, 2280, 1080))
    crop.thumbnail((cell, cell), Image.LANCZOS)
    col = i % 2
    row = i // 2
    x0 = pad + col * (cell + pad)
    y0 = pad + row * (row_h + pad)
    x = x0 + (cell - crop.width) // 2
    y = y0 + (cell - crop.height) // 2
    canvas.paste(crop, (x, y))
    draw.text((x0 + 6, y0 + cell + 6), label, fill=(201, 184, 255), font=font)
canvas.save(base / "size_compare.png")
print("saved", canvas.size)
