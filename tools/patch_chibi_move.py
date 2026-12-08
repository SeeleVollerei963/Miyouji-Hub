# -*- coding: utf-8 -*-
"""小人再缩小一点并向右移（188x232 @ 196,146）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ("g_face_frame = box(p, 176, 140, 204, 252, 0x000000, LV_OPA_TRANSP, 0, 0);",
     "g_face_frame = box(p, 196, 146, 188, 232, 0x000000, LV_OPA_TRANSP, 0, 0);"),
    ("chibi_alloc(g_face_chibi, 204, 252);", "chibi_alloc(g_face_chibi, 188, 232);"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 176, 396);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 384);"),
    ("lv_obj_set_width(g_lbl_skin_name, 204);", "lv_obj_set_width(g_lbl_skin_name, 188);"),
]
for a, b in pairs:
    assert a in s, a[:48]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
