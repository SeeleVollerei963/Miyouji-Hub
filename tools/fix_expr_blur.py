import io, json
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace(
"""    art = base.copy()
    sc = skin_at(art, eye)
    ImageDraw.Draw(art).rectangle((x0, y0, x1, y1), fill=sc)""",
"""    art = base.copy()
    # 用高斯模糊抹掉原来的眼睛（比平涂肤色自然，不会留下色块）
    exp = 3
    bx = (max(0, x0 - exp), max(0, y0 - exp), min(art.width, x1 + exp), min(art.height, y1 + exp))
    patch = art.crop(bx).filter(ImageFilter.GaussianBlur(2.2))
    art.paste(patch, (bx[0], bx[1]), patch)""")
s = s.replace("from PIL import Image, ImageDraw", "from PIL import Image, ImageDraw, ImageFilter")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("blur erase")
a = json.load(open(r"assets/pixel/anchors.json", encoding="utf-8"))
a["seele_02"]["eye"] = [66, 76, 94, 86]
a["seele_02"]["mouth"] = [80, 92]
json.dump(a, open(r"assets/pixel/anchors.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("seele_02 anchors fixed")
