import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()

# 先把"抬手处理"抽成函数（放在 handle_tap 之后），供正常抬手与软失败兜底共用
helper = """static int16_t g_tp_last_x = 0, g_tp_last_y = 0;

"""
anchor = "static void handle_tap(int x, int y) {"
assert anchor in s
s = s.replace(anchor, helper + anchor, 1)

old = """    if (probe_ok) {
      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        tp_hard_reset("探针通但读不到数据");
      }"""
new = """    if (probe_ok) {
      // 连续 2 拍读不到数据 = 手指已经离开（FT3168 无触摸时会睡），补一次抬手
      if (pressed_last && ++soft_fail >= 2) {
        soft_fail = 0;
        const int dx = max_dx, dy = max_dy;
        const uint32_t held = now_ms - press_ms;
        const bool still = (abs(dx) < 30 && abs(dy) < 30);
        Serial.printf("[tp] 软失败补抬手 held=%lums still=%d\\n", (unsigned long)held, still);
        if (held > 700 && still) {
          if (ui::m.page == ui::PAGE_FACE) ui::open_settings(true); else net::request_voice(true);
        } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
          ui::on_swipe(dx, dy);
        } else if (still) {
          handle_tap(last_x, last_y);
        }
        pressed_last = false;
        swiped = false;
      }
      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        tp_hard_reset("探针通但读不到数据");
      }"""
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("soft-fail release synthesis")
