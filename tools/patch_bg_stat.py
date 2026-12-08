# -*- coding: utf-8 -*-
"""给 bgplay 加每 2 秒统计：实际帧数 / 平均解码耗时 / 实测 fps。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

# 在任务循环里累计
old = """    vTaskDelay(pdMS_TO_TICKS(wait));"""
new = """    g_ok_count++;
    g_ok_ms_sum += g_last_ms;
    uint32_t now_ms = (uint32_t)(esp_timer_get_time() / 1000);
    if (now_ms - g_stat_at >= 2000) {
      float fps = g_ok_count * 1000.0f / (float)(now_ms - g_stat_at);
      Serial.printf("[bg] %u 帧/2s 平均解码 %ums 实测 %.1ffps\\n",
                    g_ok_count, g_ok_count ? (g_ok_ms_sum / g_ok_count) : 0, fps);
      g_ok_count = 0;
      g_ok_ms_sum = 0;
      g_stat_at = now_ms;
    }
    vTaskDelay(pdMS_TO_TICKS(wait));"""
assert old in s
s = s.replace(old, new, 1)

# 静态计数变量
anchor = "namespace {\n"
i = s.index(anchor) + len(anchor)
s = s[:i] + "static uint32_t g_ok_count = 0, g_ok_ms_sum = 0, g_stat_at = 0;\n" + s[i:]

# 启动时初始化统计基准
s = s.replace('  Serial.printf("[bg] flash 帧 %d 张',
              '  g_stat_at = (uint32_t)(esp_timer_get_time() / 1000);\n  Serial.printf("[bg] flash 帧 %d 张', 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
