# -*- coding: utf-8 -*-
"""第四轮：全局安全区内缩 + 小人贴近人像盘 + 说话按钮重排。"""
import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

m = re.search(r"#define MARGIN (\d+)", s)
print("MARGIN =", m.group(1) if m else None)
if m:
    s = s.replace(m.group(0), "#define MARGIN 26")

pairs = [
    # 人像盘缩到刚好包住小人，小人因此视觉上放大
    ("g_face_frame = box(p, 178, 134, 224, 276, C_CARD, LV_OPA_COVER, 112, accent());",
     "g_face_frame = box(p, 186, 128, 206, 256, C_CARD, LV_OPA_COVER, 103, accent());"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 178, 416);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 186, 388);"),
    ("lv_obj_set_width(g_lbl_skin_name, 224);", "lv_obj_set_width(g_lbl_skin_name, 206);"),
    # 底部说话按钮：收窄 + 上移，彻底离开圆角
    ("lv_obj_t *btn = box(p, MARGIN + 12, 446, W - (MARGIN + 12) * 2, 40, accent(), LV_OPA_30, 20,\n"
     "                      accent());",
     "lv_obj_t *btn = box(p, 36, 418, W - 72, 40, accent(), LV_OPA_35, 20, accent());"),
    # 树脂页三张卡整体上移，最后一张不再压到底部圆角
    ("lv_obj_t *c = box(p, MARGIN, 96, W - MARGIN * 2, 140, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);",
     "lv_obj_t *c = box(p, MARGIN, 92, W - MARGIN * 2, 132, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);"),
    ("lv_obj_t *d = box(p, MARGIN, 250, W - MARGIN * 2, 96, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);",
     "lv_obj_t *d = box(p, MARGIN, 232, W - MARGIN * 2, 92, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);"),
    ("lv_obj_t *g = box(p, MARGIN, 360, W - MARGIN * 2, 112, C_CARD, LV_OPA_60, 18, C_CARD_EDGE);",
     "lv_obj_t *g = box(p, MARGIN, 332, W - MARGIN * 2, 100, C_CARD, LV_OPA_60, 18, C_CARD_EDGE);"),
]
for a, b in pairs:
    assert a in s, a[:60]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp ok")
