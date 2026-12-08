# -*- coding: utf-8 -*-
"""light sleep：睡眠前刷新 PMU（vbus 判据），并加计数日志。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 计数器
if "g_sleep_cnt" not in s:
    old = "static void watch_light_sleep() {"
    assert old in s
    s = s.replace(old, "static uint32_t g_sleep_cnt = 0;\nstatic uint32_t g_sleep_ms = 0;\n\n" + old, 1)

# 2) 睡眠前刷新 PMU + 计数
old2 = """  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);
  gpio_wakeup_enable((gpio_num_t)TP_INT, GPIO_INTR_LOW_LEVEL);
  esp_sleep_enable_gpio_wakeup();
  esp_light_sleep_start();
  gpio_wakeup_disable((gpio_num_t)TP_INT);  // 醒来从这里继续；millis() 会跳过睡眠时长
  last_action = millis();"""

new2 = """  // 睡之前刷一次 PMU：vbus 判据不能用旧值，否则拔线后永远不进睡眠
  static uint32_t last_pmu = 0;
  if (now - last_pmu > 500) {
    last_pmu = now;
    hw::poll_slow();
    if (hw::state().vbus) return;
  }

  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);
  gpio_wakeup_enable((gpio_num_t)TP_INT, GPIO_INTR_LOW_LEVEL);
  esp_sleep_enable_gpio_wakeup();
  const uint32_t t_before = millis();
  esp_light_sleep_start();
  const uint32_t slept = millis() - t_before;
  g_sleep_cnt++;
  g_sleep_ms += slept;
  if ((g_sleep_cnt % 20) == 0) {
    Serial.printf("[slp] 已睡 %u 次，共 %u ms，最近 %u ms\\n", (unsigned)g_sleep_cnt,
                  (unsigned)g_sleep_ms, (unsigned)slept);
  }
  gpio_wakeup_disable((gpio_num_t)TP_INT);  // 醒来从这里继续；millis() 会跳过睡眠时长
  last_action = millis();"""

assert old2 in s, "sleep block not found"
s = s.replace(old2, new2, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
