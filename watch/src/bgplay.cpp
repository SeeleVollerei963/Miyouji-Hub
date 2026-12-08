// 动态背景：优先读 SD 卡的 /bg/f_XXXXXX.jpg 序列（省 flash、可换包），
// 没有 SD 帧时退回固件内嵌的 bg_frames.h；解码在独立任务里跑，UI 线程只负责换指针。
#include "bgplay.h"

#include <Arduino.h>
#include <SD_MMC.h>
#include <esp_heap_caps.h>
#include <esp_timer.h>

#include "JPEGDEC.h"
#include "bg_frames.h"
#include "ui.h"

namespace bgplay {
namespace {
static uint32_t g_ok_count = 0, g_ok_ms_sum = 0, g_stat_at = 0;

constexpr int FB_W = 410;
constexpr int FB_H = 502;
constexpr int MAX_FRAMES = 400;

enum Src { SRC_NONE = 0, SRC_SD = 1, SRC_FLASH = 2 };

JPEGDEC g_jpeg;
uint16_t *g_frame = nullptr;  // PSRAM：解码目标
uint8_t *g_jpg = nullptr;     // PSRAM：一帧 JPEG 原始字节
size_t g_jpg_cap = 0;

volatile int g_fps = 0;
volatile bool g_new_frame = false;
volatile bool g_run = false;
volatile bool g_stop = false;
struct Frame {
  uint8_t *p;
  uint32_t n;
};
Frame g_buf[MAX_FRAMES];      // SD 帧读进 PSRAM 后的常驻副本
size_t g_buf_bytes = 0;
constexpr size_t BUF_MAX = 4 * 1024 * 1024;

int g_frames = 0;
int g_src = SRC_NONE;
uint32_t g_last_ms = 0;
TaskHandle_t g_task = nullptr;

const char *src_name() {
  return g_src == SRC_SD ? "SD" : (g_src == SRC_FLASH ? "flash" : "none");
}

int draw_cb(JPEGDRAW *d) {
  for (int y = 0; y < d->iHeight; y++) {
    int dy = d->y + y;
    if (dy < 0 || dy >= FB_H) continue;
    uint16_t *src = d->pPixels + y * d->iWidth;
    for (int x = 0; x < d->iWidth; x++) {
      int dx = d->x + x;
      if (dx < 0 || dx >= FB_W) continue;
      g_frame[dy * FB_W + dx] = src[x];
    }
  }
  return 1;
}

bool sd_mounted() {
  // SD_MMC.begin() 在 hw::init_sd() 里做过；这里只判断能不能读到根目录
  File root = SD_MMC.open("/");
  if (!root) return false;
  bool ok = root.isDirectory();
  root.close();
  return ok;
}

bool valid_jpeg(const char *path) {
  File f = SD_MMC.open(path, FILE_READ);
  if (!f) return false;
  size_t n = f.size();
  if (n < 1024) {
    f.close();
    return false;
  }
  uint8_t head[2] = {0, 0};
  uint8_t tail[2] = {0, 0};
  f.read(head, 2);
  f.seek(n - 2);
  f.read(tail, 2);
  f.close();
  return head[0] == 0xFF && head[1] == 0xD8 && tail[0] == 0xFF && tail[1] == 0xD9;
}

int count_sd() {
  int n = 0;
  int bad = 0;
  for (int i = 1; i <= MAX_FRAMES; i++) {
    char path[40];
    snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i);
    if (!SD_MMC.exists(path)) break;
    if (!valid_jpeg(path)) {
      Serial.printf("[bg] 第 %d 帧损坏，删除重写\n", i);
      SD_MMC.remove(path);
      bad++;
      break;  // 后面编号大概率也坏了，交给 seed 重写
    }
    n++;
  }
  if (bad) n = 0;  // 触发种子重建
  return n;
}

// 第一次上卡时，把固件里内嵌的 10 帧写进 SD，用户之后可以自己往 /bg 里补帧
bool seed_one(int i) {
  char path[40];
  snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i + 1);
  const uint32_t want = BG_FRAME_SIZE[i];
  for (int attempt = 0; attempt < 3; attempt++) {
    File f = SD_MMC.open(path, FILE_WRITE);
    if (!f) return false;
    size_t w = f.write(BG_FRAMES[i], want);
    f.close();
    File v = SD_MMC.open(path, FILE_READ);
    uint32_t got = v ? (uint32_t)v.size() : 0;
    if (v) v.close();
    if (w == want && got == want) return true;
    SD_MMC.remove(path);
    vTaskDelay(pdMS_TO_TICKS(30));
  }
  return false;
}

bool seed_sd() {
  if (!SD_MMC.exists("/bg")) {
    if (!SD_MMC.mkdir("/bg")) {
      Serial.println("[bg] 建 /bg 目录失败");
      return false;
    }
  }
  int written = 0;
  for (int i = 0; i < BG_FRAME_COUNT; i++) {
    if (!seed_one(i)) {
      Serial.printf("[bg] 种子写入第 %d 帧失败，停止\n", i + 1);
      break;
    }
    written++;
  }
  Serial.printf("[bg] 已把 %d/%d 帧种子写入 SD /bg/\n", written, BG_FRAME_COUNT);
  return written > 0;
}

bool load_flash(int idx) {
  if (idx < 0 || idx >= BG_FRAME_COUNT) return false;
  if (!g_jpeg.openRAM((uint8_t *)BG_FRAMES[idx], (int)BG_FRAME_SIZE[idx], draw_cb)) return false;
  g_jpeg.setPixelType(RGB565_LITTLE_ENDIAN);
  bool ok = g_jpeg.decode(0, 0, 0) != 0;
  g_jpeg.close();
  return ok;
}

bool load_sd(int idx) {
  if (idx < 0 || idx >= g_frames || !g_buf[idx].p) return false;
  if (!g_jpeg.openRAM(g_buf[idx].p, (int)g_buf[idx].n, draw_cb)) return false;
  g_jpeg.setPixelType(RGB565_LITTLE_ENDIAN);
  bool ok = g_jpeg.decode(0, 0, 0) != 0;
  g_jpeg.close();
  return ok;
}

// 开播前把 SD 上的帧全部读进 PSRAM；返回成功读入的帧数
int preload_sd() {
  int n = 0;
  for (int i = 1; i <= MAX_FRAMES; i++) {
    char path[40];
    snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i);
    if (!SD_MMC.exists(path)) break;
    File f = SD_MMC.open(path, FILE_READ);
    if (!f) break;
    uint32_t sz = (uint32_t)f.size();
    if (sz == 0 || sz > 200 * 1024 || g_buf_bytes + sz > BUF_MAX) {
      f.close();
      break;
    }
    uint8_t *p = (uint8_t *)heap_caps_malloc(sz, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!p) {
      f.close();
      break;
    }
    size_t got = f.read(p, sz);
    f.close();
    if (got != sz || p[0] != 0xFF || p[1] != 0xD8) {
      free(p);
      break;
    }
    g_buf[n].p = p;
    g_buf[n].n = sz;
    g_buf_bytes += sz;
    n++;
  }
  Serial.printf("[bg] 预载 %d 帧到 PSRAM，共 %uKB\n", n, (unsigned)(g_buf_bytes / 1024));
  return n;
}

bool load_frame(int idx) {
  int64_t t0 = esp_timer_get_time();
  bool ok = (g_src == SRC_SD) ? load_sd(idx) : load_flash(idx);
  g_last_ms = (uint32_t)((esp_timer_get_time() - t0) / 1000);
  if (!ok) return false;
  g_new_frame = true;  // 交给 UI 线程去 set_bg_frame
  return true;
}

void task_fn(void *) {
  int idx = 0;
  while (!g_stop) {
    if (!g_run || g_fps <= 0) {
      vTaskDelay(pdMS_TO_TICKS(60));
      continue;
    }
    int64_t t0 = esp_timer_get_time();
    if (!load_frame(idx)) {
      Serial.printf("[bg] 解码失败 %s idx=%d\n", src_name(), idx);
      g_run = false;
      continue;
    }
    idx = (idx + 1) % g_frames;
    int budget = 1000 / g_fps;
    int spent = (int)((esp_timer_get_time() - t0) / 1000);
    int wait = budget - spent;
    if (wait < 5) wait = 5;
    g_ok_count++;
    g_ok_ms_sum += g_last_ms;
    uint32_t now_ms = (uint32_t)(esp_timer_get_time() / 1000);
    if (now_ms - g_stat_at >= 2000) {
      float fps = g_ok_count * 1000.0f / (float)(now_ms - g_stat_at);
      Serial.printf("[bg] %s %u 帧/2s 平均解码 %ums 实测 %.1ffps\n", src_name(), g_ok_count,
                    g_ok_count ? (g_ok_ms_sum / g_ok_count) : 0, fps);
      g_ok_count = 0;
      g_ok_ms_sum = 0;
      g_stat_at = now_ms;
    }
    vTaskDelay(pdMS_TO_TICKS(wait));
  }
  vTaskDelete(nullptr);
}

}  // namespace

const char *source_name() { return src_name(); }

bool begin() {
  g_frame = (uint16_t *)heap_caps_malloc(FB_W * FB_H * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  g_jpg = (uint8_t *)heap_caps_malloc(160 * 1024, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!g_frame || !g_jpg) {
    Serial.println("[bg] PSRAM 不足，放弃动态背景");
    return false;
  }
  memset(g_frame, 0, FB_W * FB_H * 2);
  g_jpg_cap = 160 * 1024;

  // 1) 先看 SD
  if (sd_mounted()) {
    int n = count_sd();
    if (n == 0) {
      if (seed_sd()) n = count_sd();
    }
    if (n > 0) {
      int loaded = preload_sd();
      if (loaded > 0) {
        g_frames = loaded;
        g_src = SRC_SD;
      }
    }
  }

  // 2) 退回 flash
  if (g_frames <= 0) {
    if (BG_FRAME_COUNT <= 0) {
      Serial.println("[bg] 没有可用帧，用内置静态背景");
      return false;
    }
    g_frames = BG_FRAME_COUNT;
    g_src = SRC_FLASH;
  }

  g_stat_at = (uint32_t)(esp_timer_get_time() / 1000);
  Serial.printf("[bg] 帧源=%s 共 %d 张，解码缓冲 %uKB\n", src_name(), g_frames,
                (unsigned)(g_jpg_cap / 1024));
  xTaskCreatePinnedToCore(task_fn, "bgplay", 8192, nullptr, 1, &g_task, 0);
  return true;
}

void start_fps(int fps) {
  if (g_frames <= 0) return;
  g_fps = fps < 0 ? 0 : (fps > 20 ? 20 : fps);
  g_run = g_fps > 0;
}

void stop() { g_run = false; }

bool running() { return g_run; }

int frame_count() { return g_frames; }

uint32_t frame_ms() { return g_last_ms; }

bool take_frame(uint16_t **buf) {
  if (!g_new_frame || !g_frame) return false;
  g_new_frame = false;
  *buf = g_frame;
  return true;
}

}  // namespace bgplay
