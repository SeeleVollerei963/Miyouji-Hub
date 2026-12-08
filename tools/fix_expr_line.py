import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
# 疑问：只在一只眼上画一条短横线（半闭感）+ 圆嘴；认真：两条细线 + 短横嘴
s = s.replace("""            lx0, lx1 = x0, mid - 1
            narrow(art, (lx0, y0, lx1, y1), 3, DARK)""",
"""            lx = x0 + (mid - x0) // 2
            d.line((lx - hw, y0 + 3, lx + hw, y0 + 3), fill=DARK, width=2)""")
s = s.replace("""            narrow(art, (x0, y0, x1, y1), 2, DARK)""",
"""            for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
                d.line((cx - hw, y0 + 3, cx + hw, y0 + 3), fill=DARK, width=2)""")
s = s.replace("""        narrow(art, (x0, y0, mid - 1, y1), 3, PINK)""",
"""        lx = x0 + (mid - x0) // 2
        d.line((lx - hw, y0 + 3, lx + hw, y0 + 3), fill=PINK, width=2)""")
s = s.replace("""        narrow(art, (x0, y0, x1, y1), 2, PINK)""",
"""        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.line((cx - hw, y0 + 3, cx + hw, y0 + 3), fill=PINK, width=2)""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("reverted to line cues")
