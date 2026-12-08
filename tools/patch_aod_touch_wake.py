# -*- coding: utf-8 -*-
"""AOD 下直接轮询触摸唤醒 + 插回 USB 后补写 powerlog 环形缓冲。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) AOD 期间在 loop 里直接读触摸（LVGL 的 indev 在 AOD 只在分钟变化时才跑，叫不醒）
anchor = "  drain_msgs();\n"
assert anchor in s
aod_poll = anchor + """
  // AOD 下 LVGL 不跑，触摸得自己轮询，否则叫不醒
  if (g_aod) {
    static uint32_t last_tp_poll = 0;
    const uint32_t tpn = millis();
    if (tpn - last_tp_poll >= 60) {
      last_tp_poll = tpn;
      uint8_t fnum = 0;
      int16_t tx = 0, ty = 0;
      if (ft_read(fnum, tx, ty) && fnum > 0) {
        Serial.printf("[tp] AOD 触摸唤醒 f=%u raw=%d,%d\\n", (unsigned)fnum, (int)tx, (int)ty);
        wake_screen();
      }
    }
  }
"""
s = s.replace(anchor, aod_poll, 1)

# 2) 插回 USB（或任何时刻 SD 可用）就把内存里的采样补写到 /power.csv
anchor2 = "  powerlog::tick();\n"
assert anchor2 in s
s = s.replace(anchor2, anchor2 + "  if (hw::state().vbus) powerlog::flush();\n", 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
