# -*- coding: utf-8 -*-
"""修两处显示：状态文字要认 WiFi；事件卡第二行显示"N 分钟前"而不是重复提示。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old_state = 'lv_label_set_text(g_lbl_state, m.ble_conn ? T_ONLINE : (m.wifi_conn ? T_ONLINE : T_OFFLINE));'
assert old_state in s

old_ev = '''    lv_label_set_text(g_lbl_ev_head, m.events[0].text);
    lv_label_set_text(g_lbl_ev_body, T_RESIN_FULL_SUB);'''
assert old_ev in s
new_ev = '''    lv_label_set_text(g_lbl_ev_head, m.events[0].text);
    uint32_t age = (millis() - m.events[0].ts) / 1000;
    if (age < 60) {
      lv_label_set_text(g_lbl_ev_body, T_JUST_NOW);
    } else {
      snprintf(buf, sizeof(buf), "%u分钟前", (unsigned)(age / 60));
      lv_label_set_text(g_lbl_ev_body, buf);
    }
    lv_label_set_text(g_lbl_ev_sub, T_RESIN_FULL_SUB);'''
s = s.replace(old_ev, new_ev)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp ok")

S = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui_strings.h"
t = io.open(S, encoding="utf-8").read()
if "T_JUST_NOW" not in t:
    t = t.replace('#define T_RESIN_FULL_SUB', '#define T_JUST_NOW "刚刚"\n#define T_RESIN_FULL_SUB')
    io.open(S, "w", encoding="utf-8", newline="\n").write(t)
    print("ui_strings.h ok")
