# -*- coding: utf-8 -*-
"""功能：闹钟（RTC 时间比对 + 到点亮屏/响铃/提示）。"""

import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- ui.h ----------
p = SRC + r"\ui.h"
s = io.open(p, encoding="utf-8").read()
if "alarm_on" not in s:
    old = "  bool aod = false;"
    assert old in s
    s = s.replace(
        old,
        old + "\n\n  // 闹钟（一次性的，响过自动关）\n  bool alarm_on = false;\n"
        "  uint8_t alarm_h = 7;\n  uint8_t alarm_m = 30;\n  bool alarm_fire = false;",
        1,
    )
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui.h ok")

# ---------- ui_strings.h ----------
p = SRC + r"\ui_strings.h"
s = io.open(p, encoding="utf-8").read()
if "T_ALARM_RING" not in s:
    s += '\n#define T_ALARM_RING "闹钟时间到"\n#define T_ALARM_SET "闹钟"\n'
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui_strings.h ok")

# ---------- ui.cpp：每秒比对 ----------
p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()
if "alarm_fire" not in s:
    old = "  if (m.settings_open) {"
    idx = s.find(old)
    assert idx > 0, "tick anchor"
    # 在 tick() 里插入闹钟判断（放在刷新之前）
    ins = """  // 闹钟：每秒比一次，命中就置 alarm_fire 让 main 去亮屏+响铃
  if (m.alarm_on && m.time_valid && m.time.hour == m.alarm_h && m.time.minute == m.alarm_m) {
    static int last_fire_min = -1;
    const int cur = m.time.hour * 60 + m.time.minute;
    if (last_fire_min != cur) {
      last_fire_min = cur;
      m.alarm_fire = true;
      m.alarm_on = false;
      toast(T_ALARM_RING);
      set_expr(EXPR_HAPPY);
    }
  }

"""
    s = s[:idx] + ins + s[idx:]
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui.cpp ok")

# ---------- main.cpp：串口 al + 响铃 ----------
p = SRC + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()
if "ui_alarm_sound" not in s:
    anchor = "void sidebar_never_used();" if "void sidebar_never_used();" in s else "void setup() {"
    s = s.replace(
        anchor,
        """void ui_alarm_sound() {
  for (int i = 0; i < 3; i++) {
    hw::play_tone(1320, 120);
    delay(90);
    hw::play_tone(880, 120);
    delay(90);
  }
}

void setup() {""",
        1,
    )
if '!strcmp(cmd, "al")' not in s:
    old = '  } else if (!strcmp(cmd, "pr")) {'
    assert old in s
    s = s.replace(
        old,
        """  } else if (!strcmp(cmd, "al")) {
    if (!arg || !strcmp(arg, "0")) {
      ui::m.alarm_on = false;
      Serial.println("[alarm] 已关闭");
    } else {
      int h = 7, mi = 0;
      if (sscanf(arg, "%d:%d", &h, &mi) == 2) {
        ui::m.alarm_h = (uint8_t)h;
        ui::m.alarm_m = (uint8_t)mi;
        ui::m.alarm_on = true;
        Serial.printf("[alarm] 已设置 %02d:%02d\\n", h, mi);
      } else {
        Serial.println("[alarm] 用法：al 7:30 / al 0");
      }
    }
  } else if (!strcmp(cmd, "pr")) {""",
        1,
    )
# 处理 alarm_fire
if "alarm_fire" in s and "ui_alarm_sound();" not in s:
    old2 = "  drain_msgs();"
    assert old2 in s
    s = s.replace(
        old2,
        """  if (ui::m.alarm_fire) {
    ui::m.alarm_fire = false;
    wake_screen();
    ui_alarm_sound();
    Serial.println("[alarm] 响铃");
  }

  drain_msgs();""",
        1,
    )
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp ok")
