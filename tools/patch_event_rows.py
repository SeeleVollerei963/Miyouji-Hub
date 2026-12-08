# -*- coding: utf-8 -*-
"""事件页改成 5 行（填满到 456），每行两行文字：标题 + 相对时间。"""
import io
import re

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"
ui_h = ROOT + r"\ui.h"
ui_cpp = ROOT + r"\ui.cpp"

# ---- ui.h: 事件槽位 3 -> 5
s = io.open(ui_h, encoding="utf-8").read()
s = s.replace("EventItem events[3];", "EventItem events[5];")
io.open(ui_h, "w", encoding="utf-8", newline="\n").write(s)

# ---- ui.cpp
s = io.open(ui_cpp, encoding="utf-8").read()

s = s.replace(
    "lv_obj_t *g_event_row[3] = {nullptr};\nlv_obj_t *g_event_card[3] = {nullptr};",
    "lv_obj_t *g_event_row[5] = {nullptr};\nlv_obj_t *g_event_time[5] = {nullptr};\n"
    "lv_obj_t *g_event_card[5] = {nullptr};",
)

old_build = """  for (int i = 0; i < 3; i++) {
    lv_obj_t *row = box(p, MARGIN, 92 + i * 92, W - MARGIN * 2, 80, C_CARD, LV_OPA_70, 16,
                        C_CARD_EDGE);
    g_event_card[i] = row;
    g_event_row[i] = text(row, T_NO_EVENT, F_CN, C_SUB, 16, 14);
  }"""
new_build = """  for (int i = 0; i < 5; i++) {
    lv_obj_t *row = box(p, MARGIN, 92 + i * 74, W - MARGIN * 2, 66, C_CARD, LV_OPA_70, 16,
                        C_CARD_EDGE);
    g_event_card[i] = row;
    g_event_row[i] = text(row, T_NO_EVENT, F_CN, C_SUB, 16, 10);
    g_event_time[i] = text(row, "", F_SM, C_DIM, 16, 36);
  }"""
assert old_build in s
s = s.replace(old_build, new_build)

i = s.find("void refresh_events() {")
j = s.find("\n}\n", i) + 2
new_refresh = """void refresh_events() {
  if (m.event_count == 0) {
    for (int i = 0; i < 5; i++) {
      if (i == 0) {
        lv_obj_remove_flag(g_event_card[0], LV_OBJ_FLAG_HIDDEN);
        lv_label_set_text(g_event_row[0], T_NO_EVENT);
        lv_obj_set_style_text_color(g_event_row[0], lv_color_hex(C_SUB), 0);
        lv_obj_set_pos(g_event_row[0], 16, 16);
        lv_label_set_text(g_event_time[0], "下拉刷新");
        lv_obj_set_pos(g_event_time[0], 16, 38);
      } else {
        lv_obj_add_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      }
    }
    return;
  }
  for (int i = 0; i < 5; i++) {
    if (i < m.event_count) {
      uint32_t age = (millis() - m.events[i].ts) / 1000;
      lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(g_event_row[i], m.events[i].text);
      lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_TEXT), 0);
      lv_obj_set_pos(g_event_row[i], 16, 8);
      lv_obj_set_pos(g_event_time[i], 16, 32);
      if (age < 60) {
        lv_label_set_text(g_event_time[i], T_JUST_NOW);
      } else if (age < 3600) {
        lv_label_set_text_fmt(g_event_time[i], "%u分钟前", (unsigned)(age / 60));
      } else {
        lv_label_set_text_fmt(g_event_time[i], "%u小时前", (unsigned)(age / 3600));
      }
    } else {
      lv_obj_add_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
    }
  }
}
"""
s = s[:i] + new_refresh + s[j:]

io.open(ui_cpp, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
