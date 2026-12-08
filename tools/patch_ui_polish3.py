# -*- coding: utf-8 -*-
"""第三轮：皮肤卡排版 + 设置页真实数值。"""
import io
import re

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = ROOT + r"\watch\src\ui.cpp"
UIH = ROOT + r"\watch\src\ui.h"
MAIN = ROOT + r"\watch\src\main.cpp"

# ---------- ui.h：新增字段与接口 ----------
h = io.open(UIH, encoding="utf-8").read()
if "bright_pct" not in h:
    h = h.replace("  int steps;", "  int steps;\n  uint8_t bright_pct;\n  uint8_t volume;")
    h = re.sub(r"(void set_aod\(bool on\);)",
               r"\1\n  void set_bright(uint8_t pct);\n  void set_volume(uint8_t v);", h, count=1)
    io.open(UIH, "w", encoding="utf-8", newline="\n").write(h)
    print("ui.h ok")

# ---------- ui.cpp ----------
u = io.open(UI, encoding="utf-8").read()

# 设置页数值句柄
if "g_settings_val" not in u:
    u = u.replace(
        "lv_obj_t *g_settings = nullptr;",
        "lv_obj_t *g_settings = nullptr;\n"
        "lv_obj_t *g_settings_val[8] = {nullptr};",
    )

# 设置页构建：6 行 + 关机行，数值单独存句柄
u = re.sub(
    r"  const char \*rows\[6\] = \{T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT\};\n"
    r"  for \(int i = 0; i < 6; i\+\+\) \{\n"
    r"    lv_obj_t \*r = box\(g_settings, MARGIN, 96 \+ i \* 54, W - MARGIN \* 2, 44, C_CARD, LV_OPA_70, 12, C_CARD_EDGE\);\n"
    r"    text\(r, rows\[i\], F_CN, C_TEXT, 14, 12\);\n"
    r"    text\(r, i < 2 \? T_CONNECTED : \"--\", F_CN, C_SUB, W - MARGIN \* 2 - 84, 12\);\n"
    r"  \}",
    "  const char *rows[R_UNKNOWN_MAX] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT};\n"
    "  for (int i = 0; i < R_SET_BATTERY; i++) {\n"
    "    lv_obj_t *r = box(g_settings, MARGIN, 92 + i * 50, W - MARGIN * 2, 42, C_CARD, LV_OPA_70, 12,\n"
    "                      C_CARD_EDGE);\n"
    "    text(r, rows[i], F_CN, C_TEXT, 14, 11);\n"
    "    g_settings_val[i] = text(r, \"--\", F_CN, C_SUB, W - MARGIN * 2 - 96, 11);\n"
    "    lv_obj_set_width(g_settings_val[i], 82);\n"
    "    lv_obj_set_style_text_align(g_settings_val[i], LV_TEXT_ALIGN_RIGHT, 0);\n"
    "  }",
    u,
    count=1,
)
u = u.replace('  text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 96 + 6 * 54 + 10);',
              '  text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 6 * 50 + 14);')

# 设置页刷新
if "void refresh_settings" not in u:
    u = u.replace(
        "void refresh_skins() {",
        '''void refresh_settings() {
  if (!g_settings_val[0]) return;
  char buf[32];
  lv_label_set_text(g_settings_val[R_BLE], m.ble_conn ? T_CONNECTED : (m.ble_on ? T_READY : T_OFF_LABEL));
  lv_label_set_text(g_settings_val[R_WIFI], m.wifi_conn ? T_CONNECTED : (m.wifi_on ? T_READY : T_OFF_LABEL));
  snprintf(buf, sizeof(buf), "%u%%", (unsigned)m.bright_pct);
  lv_label_set_text(g_settings_val[R_BRIGHT], buf);
  snprintf(buf, sizeof(buf), "%u%%", (unsigned)m.volume);
  lv_label_set_text(g_settings_val[R_VOLUME], buf);
  snprintf(buf, sizeof(buf), "%d 步", m.steps);
  lv_label_set_text(g_settings_val[R_STEPS], buf);
  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");
}

void refresh_skins() {''',
    )

# 枚举常量
if "R_SET_BATTERY" not in u:
    u = u.replace(
        "const uint32_t ACCENT[SKIN_COUNT]",
        "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_SET_BATTERY,\n"
        "                  R_UNKNOWN_MAX = R_SET_BATTERY };\n\n"
        "const uint32_t ACCENT[SKIN_COUNT]",
    )

# 皮肤卡：缩小卡片高度并把小人放大显示
u = u.replace(
    '    int cx = MARGIN + (i % 2) * 190;\n'
    '    int cy = 96 + (i / 2) * 196;\n'
    '    lv_obj_t *card = box(p, cx, cy, 178, 186, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);',
    '    int cx = MARGIN + (i % 2) * 190;\n'
    '    int cy = 92 + (i / 2) * 190;\n'
    '    lv_obj_t *card = box(p, cx, cy, 178, 176, C_CARD, LV_OPA_70, 18, C_CARD_EDGE);',
)
u = u.replace('    g_skin_chibi[i].img = lv_image_create(card);\n    lv_obj_remove_style_all(g_skin_chibi[i].img);\n    lv_obj_set_pos(g_skin_chibi[i].img, 41, 12);',
              '    g_skin_chibi[i].img = lv_image_create(card);\n    lv_obj_remove_style_all(g_skin_chibi[i].img);\n    lv_obj_set_pos(g_skin_chibi[i].img, 41, 10);\n    lv_image_set_scale(g_skin_chibi[i].img, 350);')
u = u.replace('    g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 140);',
              '    g_skin_lbl[i] = text(card, names[i], F_CN, C_SUB, 0, 146);')

# set_bright / set_volume
if "void set_bright" not in u:
    u = u.replace(
        "void set_aod(bool on) {",
        '''void set_bright(uint8_t pct) {
  m.bright_pct = pct;
  refresh_settings();
}

void set_volume(uint8_t v) {
  m.volume = v;
  refresh_settings();
}

void set_aod(bool on) {''',
    )

io.open(UI, "w", encoding="utf-8", newline="\n").write(u)
print("ui.cpp ok")

# ---------- main.cpp：同步亮度到 UI ----------
m = io.open(MAIN, encoding="utf-8").read()
if "ui::set_bright(" not in m:
    m = m.replace("    hw::set_brightness(g_bright_normal);\n    Serial.printf(\"[cmd] 亮度",
                  "    ui::set_bright(g_bright_pct);\n    hw::set_brightness(g_bright_normal);\n    Serial.printf(\"[cmd] 亮度")
    m = m.replace("  hw::set_brightness(g_bright_normal);\n",
                  "  hw::set_brightness(g_bright_normal);\n  ui::set_bright(g_bright_pct);\n", 1)
    io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)
    print("main.cpp ok")
