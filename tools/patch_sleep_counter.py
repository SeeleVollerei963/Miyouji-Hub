# -*- coding: utf-8 -*-
"""给 light sleep 加计数与耗时日志，便于确认它到底有没有睡。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "g_sleep_cnt" not in s:
    old = "  static bool g_sleepy = true;"
    if old not in s:
        old = "static bool g_sleepy = true;"
    assert old in s
    s = s.replace(old, old + "\nstatic uint32_t g_sleep_cnt = 0;\nstatic uint32_t g_sleep_ms = 0;", 1)

old2 = "    esp_light_sleep_start();"
assert old2 in s
new2 = """    const uint32_t t_before = millis();
    esp_light_sleep_start();
    const uint32_t slept = millis() - t_before;
    g_sleep_cnt++;
    g_sleep_ms += slept;
    if ((g_sleep_cnt % 20) == 0) {
      Serial.printf("[slp] 已睡 %u 次，共 %u ms，最近一次 %u ms\\n", (unsigned)g_sleep_cnt,
                    (unsigned)g_sleep_ms, (unsigned)slept);
    }"""
s = s.replace(old2, new2, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("sleep counter added")
