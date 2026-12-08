# -*- coding: utf-8 -*-
"""设置页加"省电模式"开关行（手动切换，自动逻辑仍在）。"""
import io

UI = r"watch/src/ui.cpp"
UH = r"watch/src/ui.h"
US = r"watch/src/ui_strings.h"
MN = r"watch/src/main.cpp"

# 1) 文案
us = io.open(US, encoding="utf-8").read()
if "T_POWER_ROW" not in us:
    us += '\n#define T_POWER_ROW "省电模式"\n#define T_ON_LABEL "开启"\n#define T_OFF_LABEL2 "关闭"\n'
io.open(US, "w", encoding="utf-8", newline="\n").write(us)

# 2) ui.h：对外接口
uh = io.open(UH, encoding="utf-8").read()
if "void set_power(bool on);" not in uh:
    uh = uh.replace("void set_bright(uint8_t pct);",
                    "void set_bright(uint8_t pct);\n  void set_power(bool on);")
io.open(UH, "w", encoding="utf-8", newline="\n").write(uh)

# 3) ui.cpp
u = io.open(UI, encoding="utf-8").read()
u = u.replace("enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_SET_BATTERY };",
              "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_POWER, R_ABOUT,\n"
              "                  R_SET_BATTERY };\nstatic bool g_power_on = false;\n"
              "extern bool power_save_on();\nextern void power_save_toggle();")
u = u.replace('const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT};',
              'const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS,\n'
              '                                   T_POWER_ROW, T_ABOUT};')
u = u.replace("""    lv_obj_set_style_text_align(g_settings_val[i], LV_TEXT_ALIGN_RIGHT, 0);
  }""",
"""    lv_obj_set_style_text_align(g_settings_val[i], LV_TEXT_ALIGN_RIGHT, 0);
    if (i == R_POWER) {
      lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
      lv_obj_add_event_cb(
          r,
          [](lv_event_t *e) {
            power_save_toggle();
            g_power_on = power_save_on();
            refresh_settings();
          },
          LV_EVENT_CLICKED, nullptr);
    }
  }""")
u = u.replace('text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 6 * 50 + 14);',
              'text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 7 * 50 + 14);')
u = u.replace('  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");',
              '  lv_label_set_text(g_settings_val[R_POWER], g_power_on ? T_ON_LABEL : T_OFF_LABEL2);\n'
              '  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");')
u = u.replace("void set_bright(uint8_t pct) {",
              "void set_power(bool on) {\n  g_power_on = on;\n  refresh_settings();\n}\n\nvoid set_bright(uint8_t pct) {")
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)

print("settings power row")
