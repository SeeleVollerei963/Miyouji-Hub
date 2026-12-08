# -*- coding: utf-8 -*-
"""顶栏再内收：左右各留 44/372，纵向下移到 y=30，彻底离开圆角。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ("g_dot_ble = dot(g_scr, MARGIN + 6, 27, 7, 0x555068);",
     "g_dot_ble = dot(g_scr, 44, 33, 7, 0x555068);"),
    ("text(g_scr, T_BLE, F_SM, C_SUB, MARGIN + 16, 22);",
     "text(g_scr, T_BLE, F_SM, C_SUB, 54, 28);"),
    ("g_dot_wifi = dot(g_scr, MARGIN + 58, 27, 7, 0x555068);",
     "g_dot_wifi = dot(g_scr, 104, 33, 7, 0x555068);"),
    ("text(g_scr, T_WIFI, F_SM, C_SUB, MARGIN + 68, 22);",
     "text(g_scr, T_WIFI, F_SM, C_SUB, 114, 28);"),
    ("g_bar_batt = bar(g_scr, W - MARGIN - 54, 26, 46, 9, C_OK, 80);",
     "g_bar_batt = bar(g_scr, W - 78, 32, 44, 9, C_OK, 80);"),
    ('g_lbl_batt = text(g_scr, "80%", F_SM, C_SUB, W - MARGIN - 104, 22);',
     'g_lbl_batt = text(g_scr, "80%", F_SM, C_SUB, W - 128, 28);'),
    ("lv_obj_t *gear = box(g_scr, W - MARGIN - 112, 18, 112, 26, 0, LV_OPA_TRANSP, 0, 0);",
     "lv_obj_t *gear = box(g_scr, W - 152, 24, 132, 28, 0, LV_OPA_TRANSP, 0, 0);"),
]
for a, b in pairs:
    assert a in s, a[:56]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
