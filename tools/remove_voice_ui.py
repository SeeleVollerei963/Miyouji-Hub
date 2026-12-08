# -*- coding: utf-8 -*-
"""删掉语音相关 UI：语音页、按住说话按钮、设置页音量行、voice 文案引用。"""

import io
import re

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------------- ui.h ----------------
p = SRC + r"\ui.h"
s = io.open(p, encoding="utf-8").read()
s = s.replace("enum Page { PAGE_FACE = 0, PAGE_RESIN, PAGE_EVENT, PAGE_VOICE, PAGE_SKIN, PAGE_ALARM, PAGE_COUNT };",
              "enum Page { PAGE_FACE = 0, PAGE_RESIN, PAGE_EVENT, PAGE_SKIN, PAGE_ALARM, PAGE_COUNT };")
s = s.replace("  bool listening = false;\n", "")
s = s.replace('  char voice_q[96] = "";\n', "")
s = s.replace('  char voice_a[128] = "";\n', "")
s = s.replace("  void set_voice_reply(const char *q, const char *a);\n", "")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------------- ui.cpp ----------------
p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 设置页：去掉音量行
s = s.replace("enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_POWER, R_ABOUT,",
              "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_STEPS, R_POWER, R_ABOUT,")
s = s.replace("  lv_label_set_text(g_settings_val[R_VOLUME], b);\n", "")

# 2) 去掉全局 label 句柄
for g in ["g_lbl_listen", "g_lbl_voice_q", "g_lbl_voice_a"]:
    s = re.sub(r"lv_obj_t \*" + g + r" = nullptr;\n", "", s)

# 3) 整个 build_voice() 删掉
i = s.find("void build_voice() {")
if i > 0:
    j = s.find("\n}\n", i)
    s = s[:i] + s[j + 3:]

# 4) refresh_voice() 删掉
i = s.find("void refresh_voice() {")
if i > 0:
    j = s.find("\n}\n", i)
    s = s[:i] + s[j + 3:]

# 5) set_voice_reply 删掉
i = s.find("void set_voice_reply(const char *q, const char *a) {")
if i > 0:
    j = s.find("\n}\n", i)
    s = s[:i] + s[j + 3:]

# 6) 调用点
s = s.replace("  build_voice();\n", "")
s = s.replace("    case PAGE_VOICE: refresh_voice(); break;\n", "")
s = s.replace("  refresh_voice();\n", "")

# 7) 表盘的"按住说话"按钮整块删掉（含点击回调）
i = s.find("  lv_obj_t *btn = box(p, 40, 424, W - 80, 38, C_CARD, LV_OPA_60, 20, accent());")
if i > 0:
    j = s.find("}, LV_EVENT_CLICKED, nullptr);", i)
    if j > 0:
        j = s.find("\n", j) + 1
        s = s[:i] + s[j:]

# 8) refresh_accent 里给按钮上色的那段（按钮没了）
s = s.replace("""  lv_obj_t *btn = lv_obj_get_child(g_page[PAGE_FACE], -1);
  if (btn) {
    lv_obj_set_style_bg_color(btn, lv_color_hex(accent()), 0);
    lv_obj_set_style_border_color(btn, lv_color_hex(accent()), 0);
  }
""", "")

# 9) listening 相关
s = s.replace("      m.listening = true;\n", "")
s = s.replace("    if (m.expr == EXPR_IDLE || m.expr == EXPR_LISTEN) {", "    if (m.expr == EXPR_IDLE) {")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui voice removed")
