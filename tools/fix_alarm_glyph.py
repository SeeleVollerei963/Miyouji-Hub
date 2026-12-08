# -*- coding: utf-8 -*-
"""闹钟页小修：减号用 ASCII，提示文案改短。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace('{"\u2212 时", -1, 0', '{"- 时", -1, 0')
s = s.replace('{"\u2212 分", 0, -1', '{"- 分", 0, -1')
s = s.replace('T_ALARM_SET "\uff1a点 时/分 的 + \u2212 调整，开关键切换"',
              'T_ALARM_SET "：点时/分按钮加减，开关键切换"')
s = s.replace('lv_obj_set_style_text_color(g_alarm_time, lv_color_hex(m.alarm_on ? C_TEXT : C_DIM), 0);',
              'lv_obj_set_style_text_color(g_alarm_time, lv_color_hex(m.alarm_on ? accent() : C_TEXT), 0);')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tweaked")
