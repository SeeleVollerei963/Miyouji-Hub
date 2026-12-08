# -*- coding: utf-8 -*-
"""去掉人像盘，只留小人（放大到 192x240 直接贴在右侧），名字跟下方。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = '''  g_face_frame = box(p, 190, 134, 196, 244, C_CARD, LV_OPA_COVER, 98, accent());
  lv_obj_set_style_border_width(g_face_frame, 2, 0);
  lv_obj_set_style_border_opa(g_face_frame, LV_OPA_30, 0);'''
new = '''  // 不再画人像盘：容器透明，只放小人（视野更大，也不挡背景）
  g_face_frame = box(p, 192, 132, 192, 240, 0x000000, LV_OPA_TRANSP, 0, 0);
  lv_obj_set_style_border_width(g_face_frame, 0, 0);'''
assert old in s
s = s.replace(old, new)

pairs = [
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 190, 382);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 192, 378);"),
    ("lv_obj_set_width(g_lbl_skin_name, 196);", "lv_obj_set_width(g_lbl_skin_name, 192);"),
]
for a, b in pairs:
    assert a in s, a[:40]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui ok")
