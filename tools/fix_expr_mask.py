import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
old = """    exp = 3
    bx = (max(0, x0 - exp), max(0, y0 - exp), min(art.width, x1 + exp), min(art.height, y1 + exp))
    patch = art.crop(bx).filter(ImageFilter.GaussianBlur(2.2))
    art.paste(patch, (bx[0], bx[1]), patch)"""
new = """    exp = 2
    bx = (max(0, x0 - exp), max(0, y0 - exp), min(art.width, x1 + exp), min(art.height, y1 + exp))
    patch = art.crop(bx).filter(ImageFilter.GaussianBlur(2.0))
    # 椭圆羽化遮罩，避免留下方形色块
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, patch.width - 1, patch.height - 1), fill=230)
    pa = patch.split()[-1]
    mask = Image.composite(mask, Image.new("L", patch.size, 0), pa.point(lambda v: 255 if v > 100 else 0))
    art.paste(patch, (bx[0], bx[1]), mask)"""
assert old in s
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("soft mask")
