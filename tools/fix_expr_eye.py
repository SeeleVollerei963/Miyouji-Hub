import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()

# seele: 疑问 = 单眼半闭 + 圆嘴；认真 = 双眼上眼睑压低 + 短横嘴
s = s.replace("""        elif expr == "think":
            erase(art, brow, 1.8)
            erase(art, mouth, 1.6)
            paste(art, part("seele", "疑惑_眉毛"), brow)
            paste(art, part("seele", "疑惑_嘴巴"), (mx - 3, my - 2, mx + 3, my + 2))""",
"""        elif expr == "think":
            erase(art, mouth, 1.6)
            # 一只眼半闭（疑问感），刘海遮眉毛所以不用眉毛
            lx = x0 + (mid - x0) // 2
            d.line((lx - hw, (y0 + y1) // 2 - 1, lx + hw, (y0 + y1) // 2 - 2), fill=DARK, width=3)
            paste(art, part("seele", "疑惑_嘴巴"), (mx - 3, my - 2, mx + 3, my + 2))""")
s = s.replace("""        elif expr == "listen":
            erase(art, brow, 1.8)
            erase(art, mouth, 1.6)
            paste(art, part("seele", "认真_眉毛"), brow)
            paste(art, part("seele", "微笑_嘴巴"), (mx - 5, my - 1, mx + 5, my + 2))""",
"""        elif expr == "listen":
            erase(art, mouth, 1.6)
            # 双眼上眼睑压低一点（专注感）
            for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
                d.line((cx - hw, y0 + 2, cx + hw, y0 + 2), fill=DARK, width=2)
            paste(art, part("seele", "微笑_嘴巴"), (mx - 5, my - 1, mx + 5, my + 2))""")

# 爱莉希雅：同样不用眉毛，用眼型 + 嘴型
s = s.replace("""    elif expr == "think":
        erase(art, brow, 1.8)
        erase(art, mouth, 1.6)
        nb0, nb1 = mx - (x1 - x0) // 3, mx + (x1 - x0) // 3
        d.line((nb0, y0 - 4, mid - 3, y0 - 6), fill=PINK, width=2)
        d.line((mid + 3, y0 - 3, nb1, y0 - 3), fill=PINK, width=2)
        d.ellipse((mx - 3, my - 3, mx + 3, my + 3), fill=(150, 70, 96, 255))""",
"""    elif expr == "think":
        erase(art, mouth, 1.6)
        lx = x0 + (mid - x0) // 2
        d.line((lx - hw, (y0 + y1) // 2 - 1, lx + hw, (y0 + y1) // 2 - 2), fill=PINK, width=3)
        d.ellipse((mx - 3, my - 3, mx + 3, my + 3), fill=(150, 70, 96, 255))""")
s = s.replace("""    elif expr == "listen":
        erase(art, brow, 1.8)
        erase(art, mouth, 1.6)
        nb0, nb1 = mx - (x1 - x0) // 3, mx + (x1 - x0) // 3
        d.line((nb0, y0 - 4, mid - 2, y0 - 4), fill=PINK, width=2)
        d.line((mid + 2, y0 - 4, nb1, y0 - 4), fill=PINK, width=2)
        d.line((mx - 4, my, mx + 4, my), fill=PINK, width=2)""",
"""    elif expr == "listen":
        erase(art, mouth, 1.6)
        for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
            d.line((cx - hw, y0 + 2, cx + hw, y0 + 2), fill=PINK, width=3)
        d.line((mx - 4, my, mx + 4, my), fill=PINK, width=2)""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("eye-shape based think/listen")
