#include "powerlog.h"

#include <SD_MMC.h>

#include "bgplay.h"
#include "hw.h"
#include "ui.h"

namespace powerlog {
namespace {

constexpr const char *PATH = "/power.csv";
constexpr uint32_t DEFAULT_INTERVAL = 30000;

uint32_t g_interval = DEFAULT_INTERVAL;
uint32_t g_next = 0;
uint32_t g_lines = 0;
bool g_ready = false;
uint32_t g_boot_ms = 0;
uint8_t g_last_sig = 0xFF;

// SD 卸载（AOD）期间先攒在内存里，唤醒后补写
struct Rec {
  uint32_t t;
  uint16_t mv;
  uint8_t pct, chg, vbus, screen, aod, wifi, ble;
  uint16_t bg;
};
constexpr int RING = 640;  // 30s × 640 ≈ 5 小时
Rec g_ring[RING];
int g_ring_n = 0;

// 状态变化时立即记录，避免"刚好在状态切换点"漏记
uint8_t signature() {
  uint8_t s = 0;
  if (hw::state().screen_on) s |= 1;
  if (ui::m.aod) s |= 2;
  if (bgplay::running()) s |= 4;
  if (ui::m.wifi_conn) s |= 8;
  if (ui::m.ble_conn) s |= 16;
  return s;
}

void flush_ring() {
  if (!g_ring_n) return;
  if (SD_MMC.cardSize() == 0) return;
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) return;
  for (int i = 0; i < g_ring_n; i++) {
    const Rec &r = g_ring[i];
    f.printf("%lu,%u,%u,%u,%u,%u,%u,%u,%u,%u\n", (unsigned long)r.t, (unsigned)r.mv,
             (unsigned)r.pct, (unsigned)r.chg, (unsigned)r.vbus, (unsigned)r.screen,
             (unsigned)r.aod, (unsigned)r.bg, (unsigned)r.wifi, (unsigned)r.ble);
  }
  f.close();
  Serial.printf("[pwr] 补写 %d 条 AOD 采样\n", g_ring_n);
  g_ring_n = 0;
}

void append_line() {
  const auto &hwst = hw::state();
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
  if (!f) return;
  uint8_t sig = signature();
  f.printf("%lu,%u,%u,%d,%u,%u,%u,%u,%u,%u\n",
           (unsigned long)(millis() / 1000),
           (unsigned)hwst.batt_mv, (unsigned)hwst.battery_pct,
           hwst.charging ? 1 : 0, hwst.vbus ? 1 : 0,
           (unsigned)(hwst.screen_on ? 1 : 0), (unsigned)(ui::m.aod ? 1 : 0),
           (unsigned)(bgplay::running() ? bgplay::frame_ms() : 0),
           (unsigned)ui::m.wifi_conn, (unsigned)ui::m.ble_conn);
  f.close();
  g_lines++;
  g_last_sig = sig;
}

}  // namespace

void begin() {
  g_boot_ms = millis();
  g_ready = true;
  g_next = millis();  // 立刻先记一条
  if (!SD_MMC.exists(PATH)) {
    File f = SD_MMC.open(PATH, FILE_WRITE);
    if (f) {
      f.println("t_s,mv,pct,chg,vbus,screen,aod,bg_ms,wifi,ble");
      f.close();
    }
  }
  Serial.println("[pwr] 功耗记录已启动 /power.csv（30 秒一条）");
}

void set_interval(uint32_t ms) { g_interval = ms ? ms : DEFAULT_INTERVAL; }
uint32_t interval() { return g_interval; }
uint32_t lines() { return g_lines; }

void tick() {
  if (!g_ready) return;
  // SD 卸载时 append_line 会落到环形缓冲
  const uint32_t now = millis();
  if ((int32_t)(now - g_next) < 0) return;
  g_next = now + g_interval;
  append_line();
}

void dump(uint32_t max_lines) {
  File f = SD_MMC.open(PATH, FILE_READ);
  if (!f) {
    Serial.println("[pwr] 没有 /power.csv");
    return;
  }
  size_t total = f.size();
  uint32_t lines_total = 0;
  for (size_t i = 0; i < total; i++) {
    if (f.read() == '\n') lines_total++;
  }
  uint32_t skip = (max_lines && lines_total > max_lines) ? lines_total - max_lines : 0;
  f.seek(0);
  uint32_t seen = 0;
  Serial.printf("[pwr] /power.csv 共 %lu 行，输出最后 %lu 行：\n",
                (unsigned long)lines_total, (unsigned long)(lines_total - skip));
  while (f.available()) {
    String l = f.readStringUntil('\n');
    if (seen++ >= skip) Serial.println(l);
  }
  f.close();
}


void flush() { flush_ring(); }

void marker(const char *tag) {
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) {
    Serial.printf("[pwr] marker 写入失败：%s\n", tag ? tag : "");
    return;
  }
  f.printf("#AB,%lu,%s\n", (unsigned long)(millis() / 1000), tag ? tag : "");
  f.close();
}

void clear() {
  SD_MMC.remove(PATH);
  File f = SD_MMC.open(PATH, FILE_WRITE);
  if (f) {
    f.println("t_s,mv,pct,chg,vbus,screen,aod,bg_ms,wifi,ble");
    f.close();
  }
  g_lines = 0;
  Serial.println("[pwr] 已清空 /power.csv");
}

}  // namespace powerlog
