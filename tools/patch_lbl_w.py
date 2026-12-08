import io
P = r"watch/src/ui.cpp"
c = io.open(P, encoding="utf-8").read()
c = c.replace("""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 72);
    lv_obj_set_width(g_skin_lbl[i], 86);""",
"""    g_skin_lbl[i] = text(card, names[i], F_SM, C_SUB, 0, 70);
    lv_obj_set_width(g_skin_lbl[i], 88);""")
io.open(P, "w", encoding="utf-8", newline="\n").write(c)
print("label width 88")
