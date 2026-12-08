import io
P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
c = c.replace("""    lv_obj_set_width(g_skin_lbl[i], 88);
    lv_obj_set_style_text_align(g_skin_lbl[i], LV_TEXT_ALIGN_CENTER, 0);
    lv_label_set_long_mode(g_skin_lbl[i], LV_LABEL_LONG_WRAP);
    lv_obj_set_style_text_line_space(g_skin_lbl[i], -2, 0);""",
"""    lv_obj_set_width(g_skin_lbl[i], 84);
    lv_obj_set_height(g_skin_lbl[i], 34);
    lv_obj_set_style_text_align(g_skin_lbl[i], LV_TEXT_ALIGN_CENTER, 0);
    lv_label_set_long_mode(g_skin_lbl[i], LV_LABEL_LONG_WRAP);
    lv_obj_set_style_text_line_space(g_skin_lbl[i], -6, 0);
    lv_obj_set_style_pad_all(g_skin_lbl[i], 0, 0);""")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("wrap 2 lines")
