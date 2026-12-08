# -*- coding: utf-8 -*-
"""小人 204x252 下移，避开日期/在线标签。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ("g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 56, 126);",
     "g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 56, 116);"),
    ("g_face_frame = box(p, 172, 118, 216, 270, 0x000000, LV_OPA_TRANSP, 0, 0);",
     "g_face_frame = box(p, 176, 140, 204, 252, 0x000000, LV_OPA_TRANSP, 0, 0);"),
    ("chibi_alloc(g_face_chibi, 216, 270);", "chibi_alloc(g_face_chibi, 204, 252);"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 172, 392);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 176, 396);"),
    ("lv_obj_set_width(g_lbl_skin_name, 216);", "lv_obj_set_width(g_lbl_skin_name, 204);"),
]
for a, b in pairs:
    assert a in s, a[:48]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
