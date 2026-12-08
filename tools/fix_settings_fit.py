import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("lv_obj_t *r = box(g_settings, MARGIN, 92 + i * 50, W - MARGIN * 2, 42, C_CARD, LV_OPA_60, 12,",
              "lv_obj_t *r = box(g_settings, MARGIN, 88 + i * 46, W - MARGIN * 2, 40, C_CARD, LV_OPA_60, 12,")
s = s.replace("text(r, rows[i], F_CN, C_TEXT, 14, 11);", "text(r, rows[i], F_CN, C_TEXT, 14, 10);")
s = s.replace("g_settings_val[i] = text(r, \"--\", F_CN, C_SUB, W - MARGIN * 2 - 96, 11);",
              "g_settings_val[i] = text(r, \"--\", F_CN, C_SUB, W - MARGIN * 2 - 96, 10);")
s = s.replace('text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 8 * 50 + 14);',
              'text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 88 + 8 * 46 + 6);')
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("settings rows 46px pitch")
