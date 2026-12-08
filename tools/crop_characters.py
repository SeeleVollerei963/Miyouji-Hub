from PIL import Image
import os

src = r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\assets\spine\封面.png'
out = r'C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\assets\characters'
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGBA')

boxes = {
    'yusheng_youling': (300, 60, 435, 275),
    'bisheng_baixi': (445, 55, 630, 280),
    'sizhi_lvzhe': (300, 285, 445, 490),
    'sisheng_lvzhe': (460, 285, 630, 490),
}
bg = 105
for name, box in boxes.items():
    crop = im.crop(box).convert('RGBA')
    px = crop.load()
    w, h = crop.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            d = ((r - bg) ** 2 + (g - bg) ** 2 + (b - bg) ** 2) ** 0.5
            gx, gy = box[0] + x, box[1] + y
            on_grid = (abs(gx - 512) <= 1 or abs(gy - 332) <= 1)
            grayish = max(r, g, b) - min(r, g, b) < 10 and 90 < r < 240
            if d < 10 or (on_grid and grayish):
                px[x, y] = (r, g, b, 0)
            elif d < 32:
                px[x, y] = (r, g, b, int(255 * (d - 10) / 22))
    bbox = crop.getbbox()
    if bbox:
        crop = crop.crop(bbox)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    path = os.path.join(out, name + '.png')
    crop.save(path)
    print(name, crop.size, path)
