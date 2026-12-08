import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()

helper = '''

def skin_above(art, box):
    a = np.asarray(art).astype(int)
    x0, y0, x1, y1 = [int(v) for v in box]
    reg = a[max(0, y1 + 1):y1 + 6, x0:x1 + 1]
    m = reg[..., 3] > 200
    if m.sum() < 4:
        return (250, 236, 226, 255)
    c = np.median(reg[m][:, :3], axis=0).astype(int)
    return (int(c[0]), int(c[1]), int(c[2]), 255)


def narrow(art, box, rows, color):
    """把眼睛上半部遮成肤色并补一条睫毛，做出"半闭/眯眼"的效果。"""
    x0, y0, x1, y1 = [int(v) for v in box]
    sc = skin_above(art, (x0, y0, x1, y1))
    d = ImageDraw.Draw(art)
    d.rectangle((x0, y0 - 1, x1, y0 + rows), fill=sc)
    d.line((x0 + 1, y0 + rows, x1 - 1, y0 + rows), fill=color, width=2)
'''
s = s.replace("\n\ndef boxes(a):", helper + "\n\ndef boxes(a):")

s = s.replace("""            lx = x0 + (mid - x0) // 2
            d.line((lx - hw, (y0 + y1) // 2 - 1, lx + hw, (y0 + y1) // 2 - 2), fill=DARK, width=3)""",
"""            lx0, lx1 = x0, mid - 1
            narrow(art, (lx0, y0, lx1, y1), 3, DARK)""")
s = s.replace("""            for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
                d.line((cx - hw, y0 + 2, cx + hw, y0 + 2), fill=DARK, width=2)""",
"""            narrow(art, (x0, y0, x1, y1), 2, DARK)""")
s = s.replace("""        lx = x0 + (mid - x0) // 2
        d.line((lx - hw, (y0 + y1) // 2 - 1, lx + hw, (y0 + y1) // 2 - 2), fill=PINK, width=3)""",
"""        narrow(art, (x0, y0, mid - 1, y1), 3, PINK)""")
s = s.replace("""        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.line((cx - hw, y0 + 2, cx + hw, y0 + 2), fill=PINK, width=3)""",
"""        narrow(art, (x0, y0, x1, y1), 2, PINK)""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("narrow-eye implemented")
