# -*- coding: utf-8 -*-
"""powerlog：AOD 期间 SD 已卸载 → 采样先进 PSRAM 环形缓冲，唤醒后补写。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\powerlog.cpp"
s = io.open(P, encoding="utf-8").read()

if "g_ring" in s:
    print("already")
else:
    s = s.replace("uint8_t g_last_sig = 0xFF;", """uint8_t g_last_sig = 0xFF;

// SD 卸载（AOD）期间先攒在内存里，唤醒后补写
struct Rec {
  uint32_t t;
  uint16_t mv;
  uint8_t pct, chg, vbus, screen, aod, wifi, ble;
  uint16_t bg;
};
constexpr int RING = 640;  // 30s × 640 ≈ 5 小时
Rec g_ring[RING];
int g_ring_n = 0;""", 1)

    s = s.replace("void append_line() {", """void flush_ring() {
  if (!g_ring_n) return;
  if (SD_MMC.cardSize() == 0) return;
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) return;
  for (int i = 0; i < g_ring_n; i++) {
    const Rec &r = g_ring[i];
    f.printf("%lu,%u,%u,%u,%u,%u,%u,%u,%u,%u\\n", (unsigned long)r.t, (unsigned)r.mv,
             (unsigned)r.pct, (unsigned)r.chg, (unsigned)r.vbus, (unsigned)r.screen,
             (unsigned)r.aod, (unsigned)r.bg, (unsigned)r.wifi, (unsigned)r.ble);
  }
  f.close();
  Serial.printf("[pwr] 补写 %d 条 AOD 采样\\n", g_ring_n);
  g_ring_n = 0;
}

void append_line() {""", 1)

    s = s.replace("""  const auto &hwst = hw::state();
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) return;""", """  const auto &hwst = hw::state();
  if (SD_MMC.cardSize() == 0) {  // SD 已卸载：先进环形缓冲
    if (g_ring_n < RING) {
      Rec &r = g_ring[g_ring_n++];
      r.t = millis() / 1000;
      r.mv = hwst.batt_mv;
      r.pct = (uint8_t)hwst.battery_pct;
      r.chg = hwst.charging ? 1 : 0;
      r.vbus = hwst.vbus ? 1 : 0;
      r.screen = hwst.screen_on ? 1 : 0;
      r.aod = ui::m.aod ? 1 : 0;
      r.bg = (uint16_t)(bgplay::running() ? bgplay::frame_ms() : 0);
      r.wifi = ui::m.wifi_conn ? 1 : 0;
      r.ble = ui::m.ble_conn ? 1 : 0;
      g_last_sig = signature();
    }
    return;
  }
  flush_ring();
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) return;""", 1)

    # tick 里的 cardSize 早退去掉（否则环形缓冲不会被写入）
    s = s.replace("  if (SD_MMC.cardSize() == 0) return;  // AOD 时 SD 已卸载",
                  "  // SD 卸载时 append_line 会落到环形缓冲", 1)

    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("ring buffer ok")
