# -*- coding: utf-8 -*-
"""闹钟页：四个步进按钮放大成 2×2 大按钮，间距统一。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = """  struct Btn { const char *label; int dh; int dm; int x; int y; };
  const Btn btns[4] = {
      {"- \u65f6", -1, 0, MARGIN + 8, 214},
      {"+ \u65f6", 1, 0, MARGIN + 8 + 84, 214},
      {"- \u5206", 0, -1, MARGIN + 8, 268},
      {"+ \u5206", 0, 1, MARGIN + 8 + 84, 268},
  };"""
new = """  struct Btn { const char *label; int dh; int dm; int x; int y; };
  const int BW = (W - MARGIN * 2 - 16) / 2;  // 171
  const Btn btns[4] = {
      {"- \u65f6", -1, 0, MARGIN, 202},
      {"+ \u65f6", 1, 0, MARGIN + BW + 16, 202},
      {"- \u5206", 0, -1, MARGIN, 268},
      {"+ \u5206", 0, 1, MARGIN + BW + 16, 268},
  };"""
assert old in s, "btns block"
s = s.replace(old, new, 1)

s = s.replace('lv_obj_t *b = box(p, btns[i].x, btns[i].y, 76, 44, C_CARD, LV_OPA_90, 14, C_CARD_EDGE);',
              'lv_obj_t *b = box(p, btns[i].x, btns[i].y, BW, 58, C_CARD, LV_OPA_90, 18, C_CARD_EDGE);', 1)

# 开关按钮与提示下移，避免贴太紧
s = s.replace('lv_obj_t *tg = box(p, MARGIN, 330, W - MARGIN * 2, 54, C_CARD, LV_OPA_90, 18, accent());',
              'lv_obj_t *tg = box(p, MARGIN, 342, W - MARGIN * 2, 58, C_CARD, LV_OPA_90, 20, accent());', 1)
s = s.replace('text(p, T_ALARM_SET "\uff1a\u70b9\u65f6/\u5206\u6309\u94ae\u52a0\u51cf\uff0c\u5f00\u5173\u952e\u5207\u6362", F_SM, C_DIM, MARGIN, 400);',
              'text(p, T_ALARM_SET "\uff1a\u70b9\u65f6/\u5206\u6309\u94ae\u52a0\u51cf\uff0c\u5f00\u5173\u952e\u5207\u6362", F_SM, C_DIM, MARGIN, 412);', 1)
s = s.replace('g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 168);',
              'g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 160);', 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("alarm buttons enlarged")
