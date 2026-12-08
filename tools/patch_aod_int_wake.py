# -*- coding: utf-8 -*-
"""修正：串口守卫放到 watch_light_sleep；AOD 改为读 INT；light sleep 用 GPIO 唤醒。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 把误插进 ab_tick 的串口守卫删掉
bad = """  if (hw::state().vbus) return;
#if defined(ARDUINO_USB_MODE)
  if (Serial.isConnected()) return;   // 串口还有人连着，说明在开发调试，别睡
#endif
    g_ab_armed = false;"""
if bad in s:
    s = s.replace(bad, "  if (hw::state().vbus) return;\n    g_ab_armed = false;", 1)
    print("removed stray guard from ab_tick")

# 2) watch_light_sleep 里加串口守卫
anchor_sleep = "  if (hw::state().vbus) return;  // 插着 USB 不睡：light sleep 会掐掉 USB 串口\n"
assert anchor_sleep in s
s = s.replace(
    anchor_sleep,
    anchor_sleep
    + "#if defined(ARDUINO_USB_MODE)\n"
    + "  if (Serial.isConnected()) return;  // 串口还连着 = 在调试，别睡\n"
    + "#endif\n",
    1,
)

# 3) light sleep 允许 GPIO（触摸 INT）低电平唤醒
old = "  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);\n  esp_light_sleep_start();"
assert old in s
s = s.replace(
    old,
    "  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);\n"
    "  gpio_wakeup_enable((gpio_num_t)TP_INT, GPIO_INTR_LOW_LEVEL);\n"
    "  esp_sleep_enable_gpio_wakeup();\n"
    "  esp_light_sleep_start();\n"
    "  gpio_wakeup_disable((gpio_num_t)TP_INT);",
    1,
)

# 4) AOD 轮询：I2C 换成读 INT 引脚
start = s.find("  // AOD 下 LVGL 不跑")
assert start > 0
marker = "        wake_screen();\n      }\n    }\n  }\n"
end = s.find(marker, start)
assert end > 0
end += len(marker)
new_block = """  // AOD 下只读触摸 INT 引脚（不碰 I2C，避免把 i2c-ng 打挂）
  if (g_aod) {
    static uint32_t last_int = 0;
    const uint32_t tin = millis();
    if (tin - last_int >= 100) {
      last_int = tin;
      if (digitalRead(TP_INT) == LOW) {
        Serial.println("[tp] AOD INT 低电平 -> 唤醒");
        wake_screen();
      }
    }
  }
"""
s = s[:start] + new_block + s[end:]

# 5) gpio 头文件
if "#include <driver/gpio.h>" not in s:
    s = s.replace("#include <esp_sleep.h>", "#include <esp_sleep.h>\n#include <driver/gpio.h>", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched ok")
