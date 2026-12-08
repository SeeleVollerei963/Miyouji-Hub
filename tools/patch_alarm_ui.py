# -*- coding: utf-8 -*-
"""闹钟做成界面：设置页新增「闹钟」行，点一下在预设时间里循环，长按关闭。"""

import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- ui.cpp ----------
p = SRC + r"\ui.cpp"
s = io.open(P := p, encoding="utf-8").read()

# 1) 枚举加一行
old = "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_SET_BATTERY };"
assert old in s
s = s.replace(old, "enum SettingRow { R_BLE = 0, R_WIFI, R_BRIGHT, R_VOLUME, R_STEPS, R_ABOUT, R_ALARM, R_SET_BATTERY };", 1)

# 2) rows[] 增加闹钟
s = s.replace(
    '  const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT};',
    '  const char *rows[R_SET_BATTERY] = {T_BLE, T_WIFI, T_BRIGHTNESS, T_VOLUME, T_STEPS, T_ABOUT, T_ALARM_SET};',
    1,
)

# 3) 预设循环 + 点击绑定（放在 rows 循环之后）
old2 = "  text(g_settings, T_POWER_OFF, F_CN, C_WARN, MARGIN, 92 + 6 * 50 + 14);"
assert old2 in s
new2 = """  // 闹钟行：点一下换一个预设，长按关闭
  {
    lv_obj_t *r = box(g_settings, MARGIN, 92 + R_ALARM * 50, W - MARGIN * 2, 42, C_CARD, LV_OPA_90, 12, C_CARD_EDGE);
    text(r, T_ALARM_SET, F_CN, C_TEXT, 14, 11);
    lv_obj_t *v = text(r, "--", F_CN, C_SUB, W - MARGIN * 2 - 96, 11);
    g_settings_val[R_ALARM] = v;
    lv_obj_set_width(v, 82);
    lv_obj_set_style_text_align(v, LV_TEXT_ALIGN_RIGHT, 0);
    lv_obj_add_flag(r, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_add_event_cb(r, [](lv_event_t *) { alarm_cycle(); }, LV_EVENT_CLICKED, nullptr);
    lv_obj_add_event_cb(r, [](lv_event_t *) { alarm_off(); }, LV_EVENT_LONG_PRESSED, nullptr);
  }

""" + old2
s = s.replace(old2, new2, 1)

# 4) alarm_cycle/alarm_off + refresh_settings 里显示
old3 = "void refresh_settings() {"
assert old3 in s
s = s.replace(
    old3,
    """static const uint8_t ALARM_PRESET[][2] = {{6, 30}, {7, 0}, {7, 30}, {8, 0}, {9, 0}, {12, 0}, {18, 0}, {22, 30}};
static const int ALARM_N = (int)(sizeof(ALARM_PRESET) / sizeof(ALARM_PRESET[0]));

void alarm_off() {
  m.alarm_on = false;
  refresh_settings();
  toast("闹钟已关闭");
}

void alarm_cycle() {
  if (!m.alarm_on) {
    m.alarm_h = ALARM_PRESET[0][0];
    m.alarm_m = ALARM_PRESET[0][1];
    m.alarm_on = true;
  } else {
    int idx = 0;
    for (int i = 0; i < ALARM_N; i++) {
      if (ALARM_PRESET[i][0] == m.alarm_h && ALARM_PRESET[i][1] == m.alarm_m) idx = i;
    }
    idx = (idx + 1) % (ALARM_N + 1);  // 最后一个是"关"
    if (idx == ALARM_N) {
      m.alarm_on = false;
    } else {
      m.alarm_h = ALARM_PRESET[idx][0];
      m.alarm_m = ALARM_PRESET[idx][1];
    }
  }
  refresh_settings();
  char b[32];
  if (m.alarm_on) {
    snprintf(b, sizeof(b), "闹钟 %02u:%02u", (unsigned)m.alarm_h, (unsigned)m.alarm_m);
    toast(b);
  } else {
    toast("闹钟已关闭");
  }
}

void refresh_settings() {""",
    1,
)

s = s.replace(
    '  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");',
    """  lv_label_set_text(g_settings_val[R_ABOUT], "v2.0");
  if (m.alarm_on) {
    snprintf(buf, sizeof(buf), "%02u:%02u", (unsigned)m.alarm_h, (unsigned)m.alarm_m);
    lv_label_set_text(g_settings_val[R_ALARM], buf);
  } else {
    lv_label_set_text(g_settings_val[R_ALARM], T_OFF_LABEL);
  }""",
    1,
)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp ok")
