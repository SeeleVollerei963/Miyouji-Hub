# -*- coding: utf-8 -*-
"""闹钟页按钮加大 + 状态栏闹钟图标 + 电池图标随电量实时变化。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

# ---------- 1) 闹钟页：按钮更高、间距更合理 ----------
s = s.replace('      {"- 时", -1, 0, MARGIN, 202},', '      {"- 时", -1, 0, MARGIN, 190},')
s = s.replace('      {"+ 时", 1, 0, MARGIN + BW + 16, 202},', '      {"+ 时", 1, 0, MARGIN + BW + 16, 190},')
s = s.replace('      {"- 分", 0, -1, MARGIN, 276},', '      {"- 分", 0, -1, MARGIN, 268},')
s = s.replace('      {"+ 分", 0, 1, MARGIN + BW + 16, 276},', '      {"+ 分", 0, 1, MARGIN + BW + 16, 268},')
s = s.replace('box(p, btns[i].x, btns[i].y, BW, 58, C_CARD, LV_OPA_90, 18, C_CARD_EDGE);',
              'box(p, btns[i].x, btns[i].y, BW, 68, C_CARD, LV_OPA_90, 20, C_CARD_EDGE);')
s = s.replace('lv_obj_t *tg = box(p, MARGIN, 350, W - MARGIN * 2, 56, C_CARD, LV_OPA_90, 20, accent());',
              'lv_obj_t *tg = box(p, MARGIN, 348, W - MARGIN * 2, 58, C_CARD, LV_OPA_90, 22, accent());')
s = s.replace('text(p, T_ALARM_SET "：点时/分按钮加减，开关键切换", F_SM, C_DIM, MARGIN, 416);',
              'text(p, T_ALARM_SET "：点时/分按钮加减，开关键切换", F_SM, C_DIM, MARGIN, 414);')
s = s.replace('g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 160);',
              'g_alarm_state = text(p, T_OFF_LABEL, F_CN, C_DIM, 0, 152);')

# ---------- 2) 状态栏：电池改"电池icon"、加闹钟图标 ----------
old_bar = '''  // 电量条 + 百分比
  g_bar_batt = bar(g_status, W - 78, 32, 44, 9, C_OK, 80);
  g_lbl_batt = text(g_status, "80%", F_SM, C_SUB, W - 128, 28);'''
new_bar = '''  // 电量：百分比 + 电池图标（外框 + 按电量伸缩的填充 + 正极）
  g_lbl_batt = text(g_status, "80%", F_SM, C_SUB, W - 104, 26);
  g_bar_batt = bar(g_status, W - 62, 27, 34, 15, C_OK, 80);
  lv_obj_set_style_radius(g_bar_batt, 3, LV_PART_MAIN);
  lv_obj_set_style_border_width(g_bar_batt, 1, LV_PART_MAIN);
  lv_obj_set_style_border_color(g_bar_batt, lv_color_hex(C_SUB), LV_PART_MAIN);
  lv_obj_set_style_bg_opa(g_bar_batt, LV_OPA_TRANSP, LV_PART_MAIN);
  lv_obj_set_style_radius(g_bar_batt, 2, LV_PART_INDICATOR);
  box(g_status, W - 27, 32, 3, 6, C_SUB, LV_OPA_COVER, 1, C_SUB);

  // 闹钟图标（铃铛）：默认隐藏，alarm_on 时显示在电池左侧
  g_ic_alarm = box(g_status, W - 92, 26, 14, 16, accent(), LV_OPA_COVER, 5, 0);
  lv_obj_add_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);
  box(g_ic_alarm, 2, 12, 10, 3, accent(), LV_OPA_COVER, 1, accent());
  box(g_ic_alarm, 5, 5, 4, 2, 0x000000, LV_OPA_TRANSP, 0, 0);'''
assert old_bar in s
s = s.replace(old_bar, new_bar)

# 变量声明
s = s.replace("lv_obj_t *g_bar_batt = nullptr;",
              "lv_obj_t *g_bar_batt = nullptr;\nlv_obj_t *g_ic_alarm = nullptr;", 1)

# ---------- 3) refresh_battery：闹钟图标显隐 + 电量颜色 ----------
s = s.replace(
    "  static bool lchg = false, lble = false, lwifi = false, lbledot = false, lwifidot = false;",
    "  static bool lchg = false, lble = false, lwifi = false, lbledot = false, lwifidot = false;\n"
    "  static bool lalarm = false;")
s = s.replace(
    "      (m.ble_conn || m.ble_on) == lbledot && (m.wifi_conn || m.wifi_on) == lwifidot) {",
    "      (m.ble_conn || m.ble_on) == lbledot && (m.wifi_conn || m.wifi_on) == lwifidot &&\n"
    "      m.alarm_on == lalarm) {")
s = s.replace("  lwifidot = (m.wifi_conn || m.wifi_on);",
              "  lwifidot = (m.wifi_conn || m.wifi_on);\n  lalarm = m.alarm_on;\n"
              "  if (m.alarm_on) lv_obj_clear_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);\n"
              "  else lv_obj_add_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);")

# ---------- 4) tick 里每拍刷新电量（原来只在 init/set_page 调，静止时不动） ----------
s = s.replace("  // 闹钟：每拍比一次，命中就置 alarm_fire 让 main 去亮屏 + 响铃",
              "  refresh_battery();\n\n  // 闹钟：每拍比一次，命中就置 alarm_fire 让 main 去亮屏 + 响铃", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui patched")
