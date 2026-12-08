# -*- coding: utf-8 -*-
"""设置层可关闭 + 计步归零 + 双击回落（带日志）"""
import io

UI, UH, US, HWC, HWH, MN = (r"watch/src/ui.cpp", r"watch/src/ui.h", r"watch/src/ui_strings.h",
                            r"watch/src/hw.cpp", r"watch/src/hw.h", r"watch/src/main.cpp")

# ---- 文案 ----
us = io.open(US, encoding="utf-8").read()
for k, v in [("T_CLOSE_ROW", "关闭设置"), ("T_STEPS_ZERO", "已归零")]:
    if k not in us:
        us += '\n#define %s "%s"\n' % (k, v)
io.open(US, "w", encoding="utf-8", newline="\n").write(us)

# ---- hw：计步归零 ----
hw = io.open(HWC, encoding="utf-8").read()
if "void steps_zero()" not in hw:
    hw = hw.replace("void poll_fast() {", "void steps_zero() {\n  g_hw.steps = 0;\n  step_last_ms = millis();\n}\n\nvoid poll_fast() {")
io.open(HWC, "w", encoding="utf-8", newline="\n").write(hw)
hh = io.open(HWH, encoding="utf-8").read()
if "steps_zero" not in hh:
    hh = hh.replace("void poll_fast();", "void steps_zero();\nvoid poll_fast();")
io.open(HWH, "w", encoding="utf-8", newline="\n").write(hh)

# ---- ui：新增"关闭设置"行 + 计步行点击归零 ----
u = io.open(UI, encoding="utf-8").read()
u = u.replace("enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_POWER, R_ABOUT,\n                  R_SET_BATTERY };",
              "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_POWER, R_ABOUT,\n"
              "                  R_CLOSE, R_SET_BATTERY };")
u = u.replace("""const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS,
                                   T_POWER_ROW, T_ABOUT};""",
              """const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS,
                                   T_POWER_ROW, T_ABOUT, T_CLOSE_ROW};""")
u = u.replace("""    if (i == R_POWER) {""",
"""    if (i == R_STEPS) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *) {
            hw::steps_zero();
            ui::toast(T_STEPS_ZERO);
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_CLOSE) {
      lv_obj_set_style_bg_opa(r, LV_OPA_30, 0);
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r, [](lv_event_t *) { open_settings(false); }, LV_EVENT_CLICKED, nullptr);
    }
    if (i == R_POWER) {""")
u = u.replace('text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 7 * 50 + 14);',
              'text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 8 * 50 + 14);')
u = u.replace('  lv_label_set_text(g_settings_val[R_POWER], g_power_on ? T_ON_LABEL : T_OFF_LABEL2);',
              '  lv_label_set_text(g_settings_val[R_POWER], g_power_on ? T_ON_LABEL : T_OFF_LABEL2);\n'
              '  lv_label_set_text(g_settings_val[R_CLOSE], "");')
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)

# ---- main：双击判定放宽 + 日志 ----
m = io.open(MN, encoding="utf-8").read()
m = m.replace("""      } else if (held < 260 && still) {""", """      } else if (still) {""")
m = m.replace("""          ui::set_page(ui::PAGE_FACE);
          g_last_tap_ms = 0;""",
"""          Serial.println("[gesture] double-tap -> face");
          ui::set_page(ui::PAGE_FACE);
          g_last_tap_ms = 0;""")
io.open(MN, "w", encoding="utf-8", newline="\n").write(m)
print("close row + steps zero + double-tap log")
