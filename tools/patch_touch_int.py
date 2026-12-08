# -*- coding: utf-8 -*-
"""改成 INT 驱动读点（FT3168 在 MONITOR 模式下 I2C 会睡，硬轮询只会 NACK 风暴）：
- INT 改下降沿（FT 系列触摸时拉低）
- 只有 INT 来了、或手指还按着时才读芯片；空闲 500ms 才做一次兜底单字节读
"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

old = """  if (g_tp_int) g_tp_int = false;  // INT 只是加速手段，不依赖它
  if ((now_ms - last_poll) < 8) {"""
new = """  const bool intf = g_tp_int;
  if (intf) g_tp_int = false;
  // 芯片睡着时读它会 NACK：只在 INT 来了、手指还按着、或空闲兜底时读
  if (!intf && !pressed_last && (now_ms - last_poll) < 500) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = LV_INDEV_STATE_REL;
    return;
  }
  if ((now_ms - last_poll) < 8) {"""
assert old in s
s = s.replace(old, new)

s = s.replace("attachInterrupt(digitalPinToInterrupt(TP_INT), tp_isr, RISING);",
              "attachInterrupt(digitalPinToInterrupt(TP_INT), tp_isr, FALLING);")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok, attach count:", s.count("FALLING"))
