# -*- coding: utf-8 -*-
"""降低触摸延迟：
1) 去掉 40ms 空闲门限、把轮询地板降到 8ms（INT 不来也能每帧取点）
2) 滑动在按下过程中就触发翻页（到 45px 立刻翻，不等抬手）
3) 硬复位不再在回调里 delay，改成置标志由 loop 执行
4) 亮屏时 LVGL 周期 33ms → 16ms，输入采样更密
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# ---- 1) 采样节流 ----
old_gate = """  const bool intf = g_tp_int;
  if (intf) g_tp_int = false;
  if (!intf && !pressed_last && (now_ms - last_poll) < 40) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = LV_INDEV_STATE_REL;
    return;
  }
  if ((now_ms - last_poll) < 20) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  last_poll = now_ms;
"""
new_gate = """  if (g_tp_int) g_tp_int = false;  // INT 只是加速手段，不依赖它
  if ((now_ms - last_poll) < 8) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  last_poll = now_ms;
"""
assert old_gate in s
s = s.replace(old_gate, new_gate)

# ---- 3) 硬复位改成非阻塞 ----
old_reset = """      fails = 0;
      pinMode(TP_RESET, OUTPUT);
      digitalWrite(TP_RESET, LOW);
      delay(10);
      digitalWrite(TP_RESET, HIGH);
      delay(60);
      // 不再动 I2C 引脚：pinMode 抢脚会让 i2c-ng 直接报 bus is not initialized
      ft_begin();
      attachInterrupt(digitalPinToInterrupt(TP_INT), tp_isr, RISING);"""
new_reset = """      fails = 0;
      g_tp_reset_req = true;  // 真正的复位放到 loop 里做，别在输入回调里 delay"""
assert old_reset in s
s = s.replace(old_reset, new_reset)

# 声明标志
s = s.replace("static void IRAM_ATTR tp_isr() { g_tp_int = true; }",
              "static bool g_tp_reset_req = false;\nstatic void IRAM_ATTR tp_isr() { g_tp_int = true; }", 1)

# ---- 2) 按下过程中触发滑动 ----
old_down = """    if (abs(x - start_x) > abs(max_dx)) max_dx = x - start_x;
    if (abs(y - start_y) > abs(max_dy)) max_dy = y - start_y;
    last_x = x;
    last_y = y;
    data->point.x = x;
    data->point.y = y;
    data->state = LV_INDEV_STATE_PR;
    pressed_last = true;"""
new_down = """    if (abs(x - start_x) > abs(max_dx)) max_dx = x - start_x;
    if (abs(y - start_y) > abs(max_dy)) max_dy = y - start_y;
    last_x = x;
    last_y = y;
    data->point.x = x;
    data->point.y = y;
    data->state = LV_INDEV_STATE_PR;
    pressed_last = true;
    // 一过阈值立刻翻页，不等抬手（手感差别很大）
    if (!swiped && (abs(max_dx) >= 45 || abs(max_dy) >= 45)) {
      swiped = true;
      const int dx = max_dx, dy = max_dy;
      if (g_tp_debug) Serial.printf("[swipe-live] dx=%d dy=%d\\n", dx, dy);
      ui::on_swipe(dx, dy);
      press_ms = millis();  // 防止松手时又被判成长按
    }"""
assert old_down in s
s = s.replace(old_down, new_down)

# 需要一个 swiped 静态量
s = s.replace("  static uint16_t fails = 0;", "  static uint16_t fails = 0;\n  static bool swiped = false;", 1)

# 按下起点时清 swiped
s = s.replace("""      max_dx = 0;
      max_dy = 0;""",
              """      max_dx = 0;
      max_dy = 0;
      swiped = false;""", 1)

# 抬手时不再重复触发翻页
s = s.replace("""      } else if (abs(dx) >= 45 || abs(dy) >= 45) {
        ui::on_swipe(dx, dy);
      }""",
              """      } else if (!swiped && (abs(dx) >= 45 || abs(dy) >= 45)) {
        ui::on_swipe(dx, dy);
      }""", 1)

# ---- 4) UI 周期 ----
s = s.replace("const uint32_t ui_period = g_hw.screen_on ? 33 : 500;",
              "const uint32_t ui_period = g_hw.screen_on ? 16 : 500;", 1)

# ---- loop 里处理复位请求（放在 poll_serial() 之后）----
s = s.replace("""    poll_serial();""",
              """    poll_serial();

    if (g_tp_reset_req) {
      g_tp_reset_req = false;
      pinMode(TP_RESET, OUTPUT);
      digitalWrite(TP_RESET, LOW);
      delay(10);
      digitalWrite(TP_RESET, HIGH);
      delay(60);
      ft_begin();
      attachInterrupt(digitalPinToInterrupt(TP_INT), tp_isr, RISING);
    }""", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
