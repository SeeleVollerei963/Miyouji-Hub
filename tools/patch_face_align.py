# -*- coding: utf-8 -*-
"""表盘版式：时间/日期左对齐到卡片左边线，状态"在线"移到左上，三卡整体上提、间距收紧。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    # 状态移到左上（卡片左边线）
    ('g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 56, 116);',
     'g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, MARGIN, 52);'),
    ("lv_obj_set_width(g_lbl_state, 56);", "lv_obj_set_width(g_lbl_state, 76);"),
    ("lv_obj_set_style_text_align(g_lbl_state, LV_TEXT_ALIGN_RIGHT, 0);",
     "lv_obj_set_style_text_align(g_lbl_state, LV_TEXT_ALIGN_LEFT, 0);"),
    # 时间/日期左对齐
    ('g_lbl_time = text(p, "21:48", F_XL, C_TEXT, W - MARGIN - 172, 40);',
     'g_lbl_time = text(p, "21:48", F_XL, C_TEXT, MARGIN - 4, 66);'),
    ('g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, W - MARGIN - 132, 102);',
     'g_lbl_date = text(p, "11月23日 周四", F_CN, C_SUB, MARGIN, 120);'),
    # 卡片上提：136 / 226 / 316（间距 6）
    ("lv_obj_t *c1 = box(p, MARGIN, 148, 168, 84,", "lv_obj_t *c1 = box(p, MARGIN, 146, 168, 84,"),
    ("lv_obj_t *c2 = box(p, MARGIN, 240, 168, 84,", "lv_obj_t *c2 = box(p, MARGIN, 236, 168, 84,"),
    ("lv_obj_t *c3 = box(p, MARGIN, 332, 168, 84,", "lv_obj_t *c3 = box(p, MARGIN, 326, 168, 84,"),
    # 人像与名字随之调整，保持右半屏居中
    ("g_face_frame = box(p, 196, 148, 188, 232, 0x000000, LV_OPA_TRANSP, 0, 0);",
     "g_face_frame = box(p, 196, 152, 188, 226, 0x000000, LV_OPA_TRANSP, 0, 0);"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 386);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 384);"),
]
for a, b in pairs:
    assert a in s, a[:56]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
