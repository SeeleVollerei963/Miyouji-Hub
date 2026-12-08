import io
p = r"tools/face_parts3.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('def happy(art, eye, color, thick=3):', 'def happy(art, eye, color, thick=4):')
s = s.replace('    hw = max(4, (x1 - x0) // 5)\n    cy = (y0 + y1) // 2',
              '    hw = max(5, (x1 - x0) // 4)\n    cy = (y0 + y1) // 2')
s = s.replace('return closed(art, eye, (86, 40, 66, 255), 3) if expr == "blink" else happy(art, eye, (86, 40, 66, 255), 3)',
              'return closed(art, eye, (70, 26, 52, 255), 4) if expr == "blink" else happy(art, eye, (70, 26, 52, 255), 4)')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("elysia bolder")
