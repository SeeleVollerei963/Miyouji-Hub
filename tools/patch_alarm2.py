# -*- coding: utf-8 -*-
"""闹钟（第二版锚点）：ui.cpp tick() 里比对，main.cpp 串口 al + 响铃。"""

import io

SRC = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- ui.cpp ----------
p = SRC + r"\ui.cpp"
s = io.open(p, encoding="utf-8").read()
if "alarm_fire" not in s:
    old = """  refresh_time();
  refresh_battery();"""
    assert old in s
    new = """  refresh_time();
  refresh_battery();

  // 闹钟：每拍比一次，命中就置 alarm_fire 让 main 去亮屏 + 响铃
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
  }"""
    s = s.replace(old, new, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui.cpp ok")

# ---------- main.cpp ----------
p = SRC + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()

if "ui_alarm_sound" not in s:
    anchor = "void setup() {"
    assert anchor in s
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

if "ui::m.alarm_fire" not in s:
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
