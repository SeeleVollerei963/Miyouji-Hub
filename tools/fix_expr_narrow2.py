import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('''def narrow(art, box, rows, color):
    """把眼睛上半部遮成肤色并补一条睫毛，做出"半闭/眯眼"的效果。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    sc = skin_above(art, (x0, y0, x1, y1))
    d = ImageDraw.Draw(art)
    d.rectangle((x0, y0 - 1, x1, y0 + rows), fill=sc)
    d.line((x0 + 1, y0 + rows, x1 - 1, y0 + rows), fill=color, width=2)''',
'''def narrow(art, box, rows, color):
    """眼睑下压：保留眼睛下半部，把上半部换成肤色，再补一条上睫毛。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0 + 1, y1 - y0 + 1
    sc = skin_above(art, (x0, y0, x1, y1))
    reg = art.crop((x0, y0, x0 + w, y0 + h))
    keep = reg.crop((0, rows, w, h))
    art.paste(keep, (x0, y0))
    d = ImageDraw.Draw(art)
    d.rectangle((x0, y0 + h - rows, x1, y1), fill=sc)
    d.line((x0, y0 + h - rows, x1, y0 + h - rows), fill=color, width=2)''')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("narrow v2")
