import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
old = "  lv_obj_set_style_bg_color(g_dot_ble, lv_color_hex(m.ble_conn ? C_OK : (m.ble_on ? 0x8E86A8 : 0x3A3350)), 0);"
new = "  if (g_dot_ble) lv_obj_set_style_bg_color(g_dot_ble, lv_color_hex(m.ble_conn ? C_OK : (m.ble_on ? 0x8E86A8 : 0x3A3350)), 0);"
assert old in s
io.open(P, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))
print("null-guard added")
