import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""    span = x1 - x0 + 1
    brow = (x0 - 1, y0 - 8, x1 + 1, y0 - 2)
    mouth = (mx - 3, my - 2, mx + 3, my + 3)
    return (x0, y0, x1, y1), brow, mouth, mx, my""",
"""    span = x1 - x0 + 1
    cx = (x0 + x1) // 2
    brow = (cx - span // 3, y0 - 5, cx + span // 3, y0 - 2)
    mouth = (cx - 3, my - 2, cx + 3, my + 3)
    return (x0, y0, x1, y1), brow, mouth, cx, my""")
s = s.replace("""        d.line((x0 + 1, y0 - 4, mid - 3, y0 - 6), fill=PINK, width=2)
        d.line((mid + 3, y0 - 3, x1 - 1, y0 - 3), fill=PINK, width=2)""",
"""        nb0, nb1 = mx - (x1 - x0) // 3, mx + (x1 - x0) // 3
        d.line((nb0, y0 - 4, mid - 3, y0 - 6), fill=PINK, width=2)
        d.line((mid + 3, y0 - 3, nb1, y0 - 3), fill=PINK, width=2)""")
s = s.replace("""        d.line((x0 + 1, y0 - 4, mid - 2, y0 - 4), fill=PINK, width=2)
        d.line((mid + 2, y0 - 4, x1 - 1, y0 - 4), fill=PINK, width=2)""",
"""        nb0, nb1 = mx - (x1 - x0) // 3, mx + (x1 - x0) // 3
        d.line((nb0, y0 - 4, mid - 2, y0 - 4), fill=PINK, width=2)
        d.line((mid + 2, y0 - 4, nb1, y0 - 4), fill=PINK, width=2)""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("brow/mouth recentred")
