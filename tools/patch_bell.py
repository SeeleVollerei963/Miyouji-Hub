# -*- coding: utf-8 -*-
"""闹钟图标改成铃铛形状（顶扣 + 铃身 + 底沿 + 铃舌）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old = """  g_ic_alarm = box(g_status, W - 146, 27, 12, 14, accent(), LV_OPA_COVER, 4, 0);
  box(g_ic_alarm, 1, 12, 10, 2, accent(), LV_OPA_COVER, 1, accent());
  box(g_ic_alarm, 5, 14, 2, 2, accent(), LV_OPA_COVER, 1, accent());"""
new = """  g_ic_alarm = box(g_status, W - 148, 26, 12, 14, 0x000000, LV_OPA_TRANSP, 0, 0);
  box(g_ic_alarm, 4, 0, 4, 2, accent(), LV_OPA_COVER, 1, 0);
  box(g_ic_alarm, 2, 2, 8, 8, accent(), LV_OPA_COVER, 4, 0);
  box(g_ic_alarm, 1, 9, 10, 2, accent(), LV_OPA_COVER, 1, 0);
  box(g_ic_alarm, 5, 11, 2, 2, accent(), LV_OPA_COVER, 1, 0);"""
assert old in s, "alarm icon block not found"
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("bell icon")
