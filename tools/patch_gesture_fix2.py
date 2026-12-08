import io
UI, UH, MN = r"watch/src/ui.cpp", r"watch/src/ui.h", r"watch/src/main.cpp"

# ui.h：暴露 settings_tap
uh = io.open(UH, encoding="utf-8").read()
if "settings_tap" not in uh:
    uh = uh.replace("void open_settings(bool on);", "void open_settings(bool on);\n  void settings_tap(int y);")
io.open(UH, "w", encoding="utf-8", newline="\n").write(uh)

# ui.cpp：实现（行高 46、起始 88，与 build_overlays 一致）
u = io.open(UI, encoding="utf-8").read()
if "void settings_tap(int y)" not in u:
    impl = """
void settings_tap(int y) {
  const int row = (y - 88) / 46;
  if (y < 88 || row < 0 || row >= R_SET_BATTERY) return;
  if (row == R_CLOSE) {
    open_settings(false);
  } else if (row == R_STEPS) {
    hw::steps_zero();
    toast(T_STEPS_ZERO);
    refresh_settings();
  } else if (row == R_POWER) {
    power_save_toggle();
    g_power_on = power_save_on();
    refresh_settings();
  }
}

"""
    i = u.find("void set_power(bool on) {")
    assert i > 0
    u = u[:i] + impl + u[i:]
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)

# main.cpp：轻点优先交给设置页；双击窗口放宽到 600ms 并打印日志
m = io.open(MN, encoding="utf-8").read()
old = """      } else if (still) {
        // 轻点：双击回表盘
        const uint32_t t = millis();
        if (g_last_tap_ms && (t - g_last_tap_ms) < 340 && abs(last_x - g_last_tap_x) < 46 &&
            abs(last_y - g_last_tap_y) < 46) {"""
new = """      } else if (still) {
        if (ui::m.settings_open) {
          Serial.printf("[gesture] settings tap y=%d\\n", last_y);
          ui::settings_tap(last_y);
        } else {
        // 轻点：双击回表盘
        const uint32_t t = millis();
        if (g_last_tap_ms && (t - g_last_tap_ms) < 600 && abs(last_x - g_last_tap_x) < 60 &&
            abs(last_y - g_last_tap_y) < 60) {"""
assert old in m
m = m.replace(old, new, 1)
m = m.replace("""          g_last_tap_ms = t;
          g_last_tap_x = last_x;
          g_last_tap_y = last_y;
        }
      }""",
"""          g_last_tap_ms = t;
          g_last_tap_x = last_x;
          g_last_tap_y = last_y;
        }
        }
      }""")
io.open(MN, "w", encoding="utf-8", newline="\n").write(m)
print("settings_tap + double-tap window 600ms")
