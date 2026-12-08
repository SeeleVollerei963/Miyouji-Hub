# -*- coding: utf-8 -*-
"""第二轮 UI 打磨：语音占位文案、事件空态隐藏、表盘状态位、设置页串口入口。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = ROOT + r"\watch\src\ui.cpp"
STR = ROOT + r"\watch\src\ui_strings.h"
MAIN = ROOT + r"\watch\src\main.cpp"

# ---------- 1) 文案 ----------
s = io.open(STR, encoding="utf-8").read()
if "T_VOICE_Q_HINT" not in s:
    s = s.replace(
        '#define T_NO_LOG      "还没有记录"',
        '#define T_NO_LOG      "还没有记录"\n'
        '#define T_VOICE_Q_HINT "你说的话会出现在这里"\n'
        '#define T_VOICE_A_HINT "希儿的回答会出现在这里"',
    )
    io.open(STR, "w", encoding="utf-8", newline="\n").write(s)
    print("ui_strings.h ok")

# ---------- 2) ui.cpp ----------
u = io.open(UI, encoding="utf-8").read()

# 2.1 事件卡片句柄
if "g_event_card" not in u:
    u = u.replace(
        "lv_obj_t *g_event_row[3] = {nullptr};",
        "lv_obj_t *g_event_row[3] = {nullptr};\n"
        "lv_obj_t *g_event_card[3] = {nullptr};",
    )
    u = u.replace(
        "    g_event_row[i] = text(row, T_NO_EVENT, F_CN, C_SUB, 16, 14);",
        "    g_event_card[i] = row;\n"
        "    g_event_row[i] = text(row, T_NO_EVENT, F_CN, C_SUB, 16, 14);",
    )

# 2.2 事件空态：只留第一张卡，并把文案居中
u = u.replace(
    '''void refresh_events() {
  if (m.event_count == 0) {
    lv_label_set_text(g_event_row[0], T_NO_EVENT);
    lv_label_set_text(g_event_row[1], "");
    lv_label_set_text(g_event_row[2], "");
    return;
  }
  for (int i = 0; i < 3; i++) {
    lv_label_set_text(g_event_row[i], (i < m.event_count) ? m.events[i].text : "");
  }
}''',
    '''void refresh_events() {
  if (m.event_count == 0) {
    lv_obj_remove_flag(g_event_card[0], LV_OBJ_FLAG_HIDDEN);
    lv_obj_add_flag(g_event_card[1], LV_OBJ_FLAG_HIDDEN);
    lv_obj_add_flag(g_event_card[2], LV_OBJ_FLAG_HIDDEN);
    lv_label_set_text(g_event_row[0], T_NO_EVENT);
    lv_obj_set_style_text_color(g_event_row[0], lv_color_hex(C_SUB), 0);
    lv_obj_set_pos(g_event_row[0], 16, 26);
    return;
  }
  for (int i = 0; i < 3; i++) {
    if (i < m.event_count) {
      lv_obj_remove_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
      lv_label_set_text(g_event_row[i], m.events[i].text);
      lv_obj_set_style_text_color(g_event_row[i], lv_color_hex(C_TEXT), 0);
      lv_obj_set_pos(g_event_row[i], 16, 14);
    } else {
      lv_obj_add_flag(g_event_card[i], LV_OBJ_FLAG_HIDDEN);
    }
  }
}''',
)

# 2.3 语音页占位文案
u = u.replace('g_lbl_voice_q = text(q, T_HOLD, F_CN, C_TEXT, 16, 12);',
              'g_lbl_voice_q = text(q, T_VOICE_Q_HINT, F_CN, C_DIM, 16, 12);')
u = u.replace('g_lbl_voice_a = text(a, T_HOLD, F_CN, C_TEXT, 16, 38);',
              'g_lbl_voice_a = text(a, T_VOICE_A_HINT, F_CN, C_DIM, 16, 38);')
u = u.replace('lv_label_set_text(g_lbl_voice_q, T_HOLD);',
              'lv_label_set_text(g_lbl_voice_q, T_VOICE_Q_HINT);')
u = u.replace('lv_label_set_text(g_lbl_voice_a, T_HOLD);',
              'lv_label_set_text(g_lbl_voice_a, T_VOICE_A_HINT);')

# 2.4 表盘：状态位挪到日期下面，人像盘不透明
u = u.replace(
    'g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 44, 92);',
    'g_lbl_state = text(p, T_ONLINE, F_SM, C_DIM, W - MARGIN - 52, 116);\n'
    '  lv_obj_set_width(g_lbl_state, 56);\n'
    '  lv_obj_set_style_text_align(g_lbl_state, LV_TEXT_ALIGN_RIGHT, 0);',
)
u = u.replace(
    'g_face_frame = box(p, 190, 132, 208, 268, C_CARD, LV_OPA_50, 104, accent());',
    'g_face_frame = box(p, 190, 132, 208, 268, C_CARD, LV_OPA_COVER, 104, accent());',
)

# 树脂页：空态只写一行
u = u.replace(
    '''    if (i < m.event_count) {
      lv_label_set_text(g_log_row[i], m.events[i].text);
    } else {
      lv_label_set_text(g_log_row[i], i == 0 ? T_NO_LOG : "");
    }''',
    '''    if (i < m.event_count) {
      lv_label_set_text(g_log_row[i], m.events[i].text);
    } else {
      lv_label_set_text(g_log_row[i], "");
    }''',
)
u = u.replace(
    '  for (int i = 0; i < 3; i++) {\n    g_log_row[i] = text(g, "--", F_SM, C_DIM, 16, 36 + i * 22);\n  }',
    '  for (int i = 0; i < 3; i++) {\n'
    '    g_log_row[i] = text(g, "", F_SM, C_DIM, 16, 34 + i * 22);\n  }\n'
    '  text(g, T_NO_LOG, F_SM, C_DIM, 16, 34);',
)

io.open(UI, "w", encoding="utf-8", newline="\n").write(u)
print("ui.cpp ok")

# ---------- 3) main.cpp：'o' 打开设置页 ----------
m = io.open(MAIN, encoding="utf-8").read()
if 'strcmp(cmd, "o")' not in m:
    m = m.replace(
        '  } else if (!strcmp(cmd, "s")) {',
        '  } else if (!strcmp(cmd, "o")) {\n'
        '    ui::open_settings(!ui::m.settings_open);\n'
        '    Serial.printf("[cmd] 设置页 = %d\\n", ui::m.settings_open);\n'
        '  } else if (!strcmp(cmd, "s")) {',
    )
    m = m.replace(
        '  Serial.println("  h           回到表盘并关闭所有浮层");',
        '  Serial.println("  h           回到表盘并关闭所有浮层");\n'
        '  Serial.println("  o           打开/关闭设置页");',
    )
    io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)
    print("main.cpp ok")
