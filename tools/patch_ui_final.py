# -*- coding: utf-8 -*-
"""收尾：树脂卡 bar/文字上移；事件页 5 行常显（空槽位显示占位）；语音页 A 卡收短 + 底部提示。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"
ui_cpp = ROOT + r"\ui.cpp"
ui_h = ROOT + r"\ui_strings.h"

s = io.open(ui_cpp, encoding="utf-8").read()

pairs = [
    ("g_bar_resin = bar(c1, 14, 60, 140, 5, accent(), 59);",
     "g_bar_resin = bar(c1, 14, 52, 140, 5, accent(), 59);"),
    ('g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 68);',
     'g_lbl_resin_sub = text(c1, "4分后满", F_SM, C_DIM, 14, 60);'),
    # 语音页：A 卡收短，底部加一行提示
    ("lv_obj_t *a = box(p, MARGIN, 298, W - MARGIN * 2, 156, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);",
     "lv_obj_t *a = box(p, MARGIN, 296, W - MARGIN * 2, 118, C_CARD, LV_OPA_70, 16, C_CARD_EDGE);"),
    ('lv_obj_t *back = box(p, MARGIN, 466, W - MARGIN * 2, 30, 0, LV_OPA_TRANSP, 0, 0);',
     'text(p, T_VOICE_TIP, F_SM, C_DIM, MARGIN + 4, 428);\n'
     '  lv_obj_t *back = box(p, MARGIN, 452, W - MARGIN * 2, 44, 0, LV_OPA_TRANSP, 0, 0);'),
]
for a, b in pairs:
    assert a in s, a[:52]
    s = s.replace(a, b)

# 事件页：空槽位不再隐藏，改成淡色占位
old = """    } else {
      lv_obj_add_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
    }
  }
}
"""
new = """    } else {
      lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(g_event_row[i], T_NO_MORE);
      lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_DIM), 0);
      lv_obj_set_pos(g_event_row[i], 16, 16);
      lv_label_set_text(g_event_time[i], "");
    }
  }
}
"""
assert old in s
s = s.replace(old, new)

# 空态也铺满 5 行
old2 = """  if (m.event_count == 0) {
    for (int i = 0; i < 5; i++) {
      if (i == 0) {"""
new2 = """  if (m.event_count == 0) {
    for (int i = 0; i < 5; i++) {
      if (i == 0) {"""
assert old2 in s

io.open(ui_cpp, "w", encoding="utf-8", newline="\n").write(s)

# 文案
u = io.open(ui_h, encoding="utf-8").read()
if "T_NO_MORE" not in u:
    u += '\n#define T_NO_MORE "暂无更多事件"\n#define T_VOICE_TIP "录音走 WiFi；断网时先存 SD，联网后自动补发"\n'
io.open(ui_h, "w", encoding="utf-8", newline="\n").write(u)
print("ok")
