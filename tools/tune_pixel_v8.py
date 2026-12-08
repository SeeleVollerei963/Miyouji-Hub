# -*- coding: utf-8 -*-
"""v8：裙子高光收成左侧窄条，避免胸口一大块白。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\pixel_v4.py"
s = io.open(P, encoding="utf-8").read()

old = '''                d.polygon([(25, 43 + cy), (32, 43 + cy), (30, 50 + cy), (30, 66 + cy), (16, 66 + cy), (20, 50 + cy)],
              fill=p["dress_hi"])'''
new = '''                d.polygon([(25, 43 + cy), (30, 43 + cy), (28, 50 + cy), (26, 66 + cy), (20, 66 + cy), (22, 50 + cy)],
              fill=p["dress_hi"])'''
if old not in s:
    old2 = '''    d.polygon([(25, 43 + cy), (32, 43 + cy), (30, 50 + cy), (30, 66 + cy), (16, 66 + cy), (20, 50 + cy)],
              fill=p["dress_hi"])'''
    assert old2 in s, "highlight polygon not found"
    s = s.replace(old2, new.strip())
else:
    s = s.replace(old, new.strip())

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("v8")
