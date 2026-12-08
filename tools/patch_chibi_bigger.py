import io
P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
c = c.replace("g_face_frame = box(p, 196, 146, 188, 226, 0x000000, LV_OPA_TRANSP, 0, 0);",
              "g_face_frame = box(p, 186, 120, 212, 266, 0x000000, LV_OPA_TRANSP, 0, 0);")
c = c.replace("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 196, 384);",
              "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 186, 390);")
c = c.replace("lv_obj_set_width(g_lbl_skin_name, 188);", "lv_obj_set_width(g_lbl_skin_name, 212);")
c = c.replace("chibi_alloc(g_face_chibi, 188, 232);", "chibi_alloc(g_face_chibi, 212, 266);")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("chibi 212x266 at (186,120)")
