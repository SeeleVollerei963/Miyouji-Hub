# -*- coding: utf-8 -*-
"""触摸：探针通但反复读不到数据时，也做一次彻底重初始化；空闲轮询放宽到 40ms。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 软失败计数：探针通但读不到 -> 累计 40 次强制 re-init
old = "    if (probe_ok) {\n"
assert old in s
new = """    static uint32_t soft_fail = 0;
    if (probe_ok) {
      if (++soft_fail >= 40) {
        soft_fail = 0;
        pressed_last = false;
        Serial.println("[tp] 探针通但一直读不到数据 -> 重新初始化触摸");
        ft_begin();
      }
"""
s = s.replace(old, new, 1)

# 探针失败时清零软失败
old2 = "    // 整串 NACK：保持按下状态，连续失败才硬复位（TP_RST + 重挂总线 + 重初始化）\n"
assert old2 in s
s = s.replace(old2, "    soft_fail = 0;\n" + old2, 1)

# 2) 空闲兜底轮询 120ms -> 40ms（INT 不可靠，靠这个节奏保证响应）
old3 = "  if (!intf && !pressed_last && (now_ms - last_poll) < 120) {"
assert old3 in s
s = s.replace(old3, "  if (!intf && !pressed_last && (now_ms - last_poll) < 40) {", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
