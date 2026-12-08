import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('''def closed(art, eye, color):
    x0, y0, x1, y1 = eye
    d = ImageDraw.Draw(art)
    mid = (x0 + x1) // 2
    hw = max(3, (x1 - x0) // 6)
    cy = (y0 + y1) // 2
    for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
        d.line((cx - hw, cy + 1, cx + hw, cy + 1), fill=color, width=2)
    return art''','''def closed(art, eye, color, thick=2):
    x0, y0, x1, y1 = eye
    d = ImageDraw.Draw(art)
    mid = (x0 + x1) // 2
    hw = max(3, (x1 - x0) // 6)
    cy = (y0 + y1) // 2
    for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
        d.line((cx - hw, cy + 1, cx + hw, cy + 1), fill=color, width=thick)
        d.line((cx - hw, cy, cx + hw, cy), fill=color, width=thick)
    return art''')
s = s.replace('''def happy(art, eye, color):
    x0, y0, x1, y1 = eye
    d = ImageDraw.Draw(art)
    mid = (x0 + x1) // 2
    hw = max(3, (x1 - x0) // 6)
    cy = (y0 + y1) // 2 - 1
    for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
        d.arc((cx - hw, cy - 2, cx + hw, cy + 4), 200, 340, fill=color, width=2)
    return art''','''def happy(art, eye, color, thick=3):
    x0, y0, x1, y1 = eye
    d = ImageDraw.Draw(art)
    mid = (x0 + x1) // 2
    hw = max(4, (x1 - x0) // 5)
    cy = (y0 + y1) // 2
    for cx in (x0 + (mid - x0) // 2, mid + (x1 - mid) // 2):
        d.arc((cx - hw, cy - 3, cx + hw, cy + 5), 200, 340, fill=color, width=thick)
    return art''')
s = s.replace('return closed(art, eye, (120, 62, 92, 255)) if expr == "blink" else happy(art, eye, (120, 62, 92, 255))',
              'return closed(art, eye, (86, 40, 66, 255), 3) if expr == "blink" else happy(art, eye, (86, 40, 66, 255), 3)')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("strokes thickened")
