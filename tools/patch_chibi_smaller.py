import io
P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
c = c.replace("g_face_frame = box(p, 182, 118, 216, 272, 0x000000, LV_OPA_TRANSP, 0, 0);",
              "g_face_frame = box(p, 201, 128, 196, 246, 0x000000, LV_OPA_TRANSP, 0, 0);")
c = c.replace("chibi_alloc(g_face_chibi, 216, 272);", "chibi_alloc(g_face_chibi, 196, 246);")
c = c.replace("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 186, 390);",
              "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 201, 380);")
c = c.replace("lv_obj_set_width(g_lbl_skin_name, 212);", "lv_obj_set_width(g_lbl_skin_name, 196);")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("chibi 196x246 @ (201,128)")
