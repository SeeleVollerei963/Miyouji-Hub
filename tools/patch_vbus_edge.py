# -*- coding: utf-8 -*-
"""插拔沿打印本轮 light sleep 统计，方便"拔线→插回"判读。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "vbus_prev" in s:
    print("already patched")
else:
    old = "  if (hw::state().vbus) powerlog::flush();"
    assert old in s
    new = """  {
    // 插拔沿：报一次本轮睡眠统计（拔线测试后插回即可判读）
    static bool vbus_prev = true;
    const bool vbus_now = hw::state().vbus;
    if (vbus_now && !vbus_prev) {
      Serial.printf("[slp] 本轮共睡 %u 次，累计 %u ms\\n", (unsigned)g_sleep_cnt,
                    (unsigned)g_sleep_ms);
    }
    vbus_prev = vbus_now;
  }
""" + old
    s = s.replace(old, new, 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("vbus edge log added")
