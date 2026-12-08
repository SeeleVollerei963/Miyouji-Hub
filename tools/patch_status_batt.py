# -*- coding: utf-8 -*-
"""状态栏右侧重排：闹钟图标 | 百分比 | 电池图标（含正极）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = s[s.index("  // 电量：百分比 + 电池图标"):s.index("  // 设置入口")]
new = '''  // 电量：百分比 + 电池图标（外框 + 按电量伸缩的填充 + 正极）
  g_lbl_batt = text(g_status, "80%", F_SM, C_SUB, W - 118, 26);
  lv_obj_set_width(g_lbl_batt, 54);
  lv_obj_set_style_text_align(g_lbl_batt, LV_TEXT_ALIGN_RIGHT, 0);

  g_bar_batt = bar(g_status, W - 58, 27, 32, 15, C_OK, 80);
  lv_obj_set_style_radius(g_bar_batt, 3, LV_PART_MAIN);
  lv_obj_set_style_border_width(g_bar_batt, 1, LV_PART_MAIN);
  lv_obj_set_style_border_color(g_bar_batt, lv_color_hex(C_SUB), LV_PART_MAIN);
  lv_obj_set_style_bg_opa(g_bar_batt, LV_OPA_TRANSP, LV_PART_MAIN);
  lv_obj_set_style_pad_all(g_bar_batt, 2, LV_PART_MAIN);
  lv_obj_set_style_radius(g_bar_batt, 2, LV_PART_INDICATOR);
  box(g_status, W - 25, 31, 3, 7, C_SUB, LV_OPA_COVER, 1, C_SUB);

  // 闹钟图标（铃铛）：alarm_on 时出现在百分比左侧
  g_ic_alarm = box(g_status, W - 146, 27, 12, 14, accent(), LV_OPA_COVER, 4, 0);
  box(g_ic_alarm, 1, 12, 10, 2, accent(), LV_OPA_COVER, 1, accent());
  box(g_ic_alarm, 5, 14, 2, 2, accent(), LV_OPA_COVER, 1, accent());
  lv_obj_add_flag(g_ic_alarm, LV_OBJ_FLAG_HIDDEN);

'''
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("status bar relaid")
