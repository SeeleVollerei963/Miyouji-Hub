# -*- coding: utf-8 -*-
"""闹钟页：两行按钮间距统一成 16px。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ('{"- \u5206", 0, -1, MARGIN, 268}', '{"- \u5206", 0, -1, MARGIN, 276}'),
    ('{"+ \u5206", 0, 1, MARGIN + BW + 16, 268}', '{"+ \u5206", 0, 1, MARGIN + BW + 16, 276}'),
    ('lv_obj_t *tg = box(p, MARGIN, 342, W - MARGIN * 2, 58,',
     'lv_obj_t *tg = box(p, MARGIN, 350, W - MARGIN * 2, 56,'),
    ('F_SM, C_DIM, MARGIN, 412);', 'F_SM, C_DIM, MARGIN, 416);'),
]
for a, b in pairs:
    if a in s:
        s = s.replace(a, b, 1)
    else:
        print("miss:", a[:40])

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("spacing fixed")
