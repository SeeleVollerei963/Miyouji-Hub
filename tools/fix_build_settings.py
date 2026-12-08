import io
p = r"watch/src/ui.cpp"
lines = io.open(p, encoding="utf-8").read().split("\n")
# 找到需要替换的区间：从 "// 底部语音按钮" 到 T_POWER_OFF 那行
i0 = next(k for k, l in enumerate(lines) if l.strip() == "// 底部语音按钮")
i1 = next(k for k, l in enumerate(lines) if "text(g_settings, T_POWER_OFF" in l)

new = '''  // 底部语音按钮已删除（音频通路放弃）
}

void build_settings() {
  g_settings = box(g_scr, 0, 0, W, H, 0x0B0A12, LV_OPA_COVER, 0, 0);
  lv_obj_add_flag(g_settings, LV_OBJ_FLAG_HIDDEN);
  text(g_settings, T_SETTINGS, F_CN, C_TEXT, MARGIN, 56);

  static const char *rows[] = {T_BLE, T_WIFI, T_BRIGHT, T_STEPS, T_POWER_ROW, T_ABOUT, T_CLOSE};
  const int nrow = (int)(sizeof(rows) / sizeof(rows[0]));
  for (int i = 0; i < nrow; i++) {
    lv_obj_t *r = box(g_settings, MARGIN, 88 + i * 46, W - MARGIN * 2, 40, C_CARD, LV_OPA_60, 12, C_CARD_EDGE);
    text(r, rows[i], F_CN, C_TEXT, 14, 10);
    g_settings_val[i] = text(r, "--", F_CN, C_SUB, W - MARGIN * 2 - 96, 10);

    if (i == R_STEPS) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) {
            hw::steps_zero();
            toast(T_STEPS_ZERO);
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_CLOSE) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) { open_settings(false); },
          LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_POWER) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) {
            power_save_toggle();
            g_power_on = power_save_on();
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
  }
  text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 88 + nrow * 46 + 6);'''
lines[i0:i1 + 1] = new.split("\n")
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("build_settings rebuilt")
