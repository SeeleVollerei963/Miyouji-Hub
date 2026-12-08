# -*- coding: utf-8 -*-
"""皮肤页回到 4 列 × 3 行（保持用户描述的行列位置），名字超宽时自动换行。"""
import io

P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
old = """    int cx = MARGIN + (i % 3) * 120;
    int cy = 92 + (i / 3) * 104;
    lv_obj_t *card = box(p, cx, cy, 114, 96, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);"""
new = """    int cx = MARGIN + (i % 4) * 94;
    int cy = 92 + (i / 4) * 114;
    lv_obj_t *card = box(p, cx, cy, 88, 106, C_CARD, LV_OPA_60, 14, C_CARD_EDGE);"""
assert old in c
c = c.replace(old, new)
c = c.replace("""    lv_obj_set_pos(g_skin_chibi[i].img, 29, 2);

    lv_image_set_src""", """    lv_obj_set_pos(g_skin_chibi[i].img, 16, 2);

    lv_image_set_src""")
c = c.replace("""    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    lv_obj_set_pos(g_skin_chibi[i].img, 29, 2);""",
"""    lv_obj_set_size(g_skin_chibi[i].img, g_skin_chibi[i].w, g_skin_chibi[i].h);
    lv_obj_set_pos(g_skin_chibi[i].img, 16, 2);""")
c = c.replace("""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 74);
    lv_obj_set_width(g_skin_lbl[i], 114);
    lv_obj_set_style_text_align(g_skin_lbl[i], LV_TEXT_ALIGN_CENTER, 0);""",
"""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 72);
    lv_obj_set_width(g_skin_lbl[i], 86);
    lv_obj_set_style_text_align(g_skin_lbl[i], LV_TEXT_ALIGN_CENTER, 0);
    lv_label_set_long_mode(g_skin_lbl[i], LV_LABEL_LONG_WRAP);
    lv_obj_set_style_text_line_space(g_skin_lbl[i], -2, 0);""")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("4x3 grid + wrap labels")
