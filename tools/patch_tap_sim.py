import io
M = r"watch/src/main.cpp"
s = io.open(M, encoding="utf-8").read()

# 抽出"轻点处理"为函数，触摸与串口命令共用
helper = """static void handle_tap(int x, int y) {
  if (ui::m.settings_open) {
    Serial.printf("[gesture] settings tap y=%d\\n", y);
    ui::settings_tap(y);
    return;
  }
  const uint32_t t = millis();
  if (g_last_tap_ms && (t - g_last_tap_ms) < 600 && abs(x - g_last_tap_x) < 60 &&
      abs(y - g_last_tap_y) < 60) {
    Serial.println("[gesture] double-tap -> face");
    ui::set_page(ui::PAGE_FACE);
    g_last_tap_ms = 0;
  } else {
    g_last_tap_ms = t;
    g_last_tap_x = x;
    g_last_tap_y = y;
    Serial.printf("[gesture] tap x=%d y=%d\\n", x, y);
  }
}

"""
i = s.find("static void touch_read_cb(")
assert i > 0
s = s[:i] + helper + s[i:]

old = """      } else if (still) {
        if (ui::m.settings_open) {
          Serial.printf("[gesture] settings tap y=%d\\n", last_y);
          ui::settings_tap(last_y);
        } else {
        // 轻点：双击回表盘
        const uint32_t t = millis();
        if (g_last_tap_ms && (t - g_last_tap_ms) < 600 && abs(last_x - g_last_tap_x) < 60 &&
            abs(last_y - g_last_tap_y) < 60) {
          Serial.println("[gesture] double-tap -> face");
          ui::set_page(ui::PAGE_FACE);
          g_last_tap_ms = 0;
        } else {
          g_last_tap_ms = t;
          g_last_tap_x = last_x;
          g_last_tap_y = last_y;
        }
        }
      }"""
assert old in s
s = s.replace(old, "      } else if (still) {\n        handle_tap(last_x, last_y);\n      }", 1)

# 串口命令 tap x y
if '"tap"' not in s:
    anchor = '} else if (!strcmp(cmd, "P")) {'
    s = s.replace(anchor, '} else if (!strcmp(cmd, "tap")) {\n      int tx = 0, ty = 0;\n      if (arg && sscanf(arg, "%d %d", &tx, &ty) == 2) {\n        Serial.printf("[tap-cmd] %d,%d\\n", tx, ty);\n        handle_tap(tx, ty);\n      }\n    ' + anchor, 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(s)
print("handle_tap + tap command")
