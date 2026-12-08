# -*- coding: utf-8 -*-
"""第三卡改回三行但紧凑（348..418），说话按钮再下移到 424。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ("lv_obj_t *c3 = box(p, MARGIN, 348, 168, 62,", "lv_obj_t *c3 = box(p, MARGIN, 348, 168, 70,"),
    ('g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 30);',
     'g_lbl_ev_body = text(c3, "2分钟前", F_SM, C_DIM, 14, 28);'),
    ("g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 62, 30);",
     "g_lbl_ev_sub = text(c3, T_RESIN_FULL_SUB, F_SM, C_SUB, 14, 48);"),
    ("lv_obj_t *btn = box(p, 40, 420, W - 80, 38,", "lv_obj_t *btn = box(p, 40, 424, W - 80, 38,"),
]
for a, b in pairs:
    assert a in s, a[:50]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
