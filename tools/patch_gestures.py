import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("""  } else if (dy >= 50 && m.page != PAGE_FACE) {
    set_page(PAGE_FACE);
  }""",
"""  } else if (dy >= 50 && m.page != PAGE_FACE) {
    set_page(PAGE_FACE);          // 下滑回表盘
  } else if (dy <= -50 && m.page != PAGE_EVENT) {
    set_page(PAGE_EVENT);         // 上滑看事件
  }""")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)

M = r"watch/src/main.cpp"
c = io.open(M, encoding="utf-8").read()

# 双击状态
if "g_last_tap_ms" not in c:
    anchor = "static void touch_read_cb(lv_indev_t *indev, lv_indev_data_t *data) {"
    pre = """static uint32_t g_last_tap_ms = 0;
static int g_last_tap_x = 0, g_last_tap_y = 0;

"""
    c = c.replace(anchor, pre + anchor, 1)

old = """      if (held > 700 && abs(dx) < 30 && abs(dy) < 30) {
        net::request_voice(true);  // 长按任意位置说话
      } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
        ui::on_swipe(dx, dy);
      }"""
new = """      const bool still = (abs(dx) < 30 && abs(dy) < 30);
      if (held > 700 && still) {
        // 长按表盘进设置；其它页长按还是"按住说话"
        if (ui::m.page == ui::PAGE_FACE) {
          ui::open_settings(true);
        } else {
          net::request_voice(true);
        }
      } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
        ui::on_swipe(dx, dy);
      } else if (held < 260 && still) {
        // 轻点：双击回表盘
        const uint32_t t = millis();
        if (g_last_tap_ms && (t - g_last_tap_ms) < 340 && abs(last_x - g_last_tap_x) < 46 &&
            abs(last_y - g_last_tap_y) < 46) {
          ui::set_page(ui::PAGE_FACE);
          g_last_tap_ms = 0;
        } else {
          g_last_tap_ms = t;
          g_last_tap_x = last_x;
          g_last_tap_y = last_y;
        }
      }"""
assert old in c
c = c.replace(old, new, 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(c)
print("gestures: swipe-up -> events, long-press face -> settings, double-tap -> face")
