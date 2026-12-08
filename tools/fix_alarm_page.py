# -*- coding: utf-8 -*-
"""修 alarm 页：去掉 ui_sound_tap 依赖，补回 refresh_settings 定义。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 去掉找不到定义的 ui_sound_tap 声明与调用
s = s.replace("extern void ui_sound_tap();\nvoid ui_sound_tap();\n\n", "", 1)
s = s.replace("  refresh_alarm();\n  ui_sound_tap();\n}", "  refresh_alarm();\n}", 1)
s = s.replace("    refresh_alarm();\n    ui_sound_tap();\n", "    refresh_alarm();\n", 1)

# 2) 补回 refresh_settings（6 行，无闹钟）
anchor = "// ---------------------------------------------------------------- 闹钟页 ---"
assert anchor in s
impl = '''void refresh_settings() {
  char b[24];
  lv_label_set_text(g_settings_val[R_BLE], m.ble_conn ? T_CONNECTED : T_READY);
  lv_label_set_text(g_settings_val[R_WIFI], m.wifi_conn ? T_CONNECTED : T_OFF_LABEL);
  snprintf(b, sizeof(b), "%u%%", (unsigned)m.bright_pct);
  lv_label_set_text(g_settings_val[R_BRIGHT], b);
  snprintf(b, sizeof(b), "%u%%", (unsigned)m.volume);
  lv_label_set_text(g_settings_val[R_VOLUME], b);
  snprintf(b, sizeof(b), "%u 步", (unsigned)m.steps);
  lv_label_set_text(g_settings_val[R_STEPS], b);
  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");
}

'''
s = s.replace(anchor, impl + anchor, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("fixed")
