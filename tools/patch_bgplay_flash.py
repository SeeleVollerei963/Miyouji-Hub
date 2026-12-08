# -*- coding: utf-8 -*-
"""bgplay 改成从 flash 里的 bg_frames.h 取帧（LittleFS 在这块板子上和 mklittlefs 镜像不兼容，
   先走 flash 路线把动画跑起来；SD/LittleFS 版本留在代码里，日后兼容了再切）。"""
import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace('#include "JPEGDEC.h"', '#include "JPEGDEC.h"\n#include "bg_frames.h"', 1)

# 用 flash 帧表替换 LittleFS 读取
old_load = s[s.index("bool load_frame(int idx) {"):s.index("void task_fn(void *) {")]
new_load = '''bool load_frame(int idx) {
  if (idx < 0 || idx >= BG_FRAME_COUNT) return false;
  const uint8_t *jpg = BG_FRAMES[idx];
  uint32_t n = BG_FRAME_SIZE[idx];

  int64_t t0 = esp_timer_get_time();
  if (!g_jpeg.openRAM((uint8_t *)jpg, (int)n, draw_cb)) return false;
  g_jpeg.setPixelType(RGB565_LITTLE_ENDIAN);
  bool ok = g_jpeg.decode(0, 0, 0) != 0;
  g_jpeg.close();
  g_last_ms = (uint32_t)((esp_timer_get_time() - t0) / 1000);
  if (!ok) return false;

  g_new_frame = true;  // 交给 UI 线程去 set_bg_frame
  return true;
}

'''
s = s.replace(old_load, new_load, 1)

# begin()：直接看 flash 帧表，不再强依赖文件系统
old_begin = s[s.index("bool begin() {"):s.index("void start_fps(int fps) {")]
new_begin = '''bool begin() {
  g_frames = BG_FRAME_COUNT;
  if (g_frames <= 0) {
    Serial.println("[bg] flash 里没有背景帧，用内置静态背景");
    return false;
  }

  g_frame = (uint16_t *)heap_caps_malloc(FB_W * FB_H * 2, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  g_jpg = (uint8_t *)heap_caps_malloc(160 * 1024, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!g_frame || !g_jpg) {
    Serial.println("[bg] PSRAM 不足，放弃动态背景");
    return false;
  }
  memset(g_frame, 0, FB_W * FB_H * 2);
  g_jpg_cap = 160 * 1024;

  Serial.printf("[bg] flash 帧 %d 张，解码缓冲 %uKB\\n", g_frames, (unsigned)(g_jpg_cap / 1024));
  xTaskCreatePinnedToCore(task_fn, "bgplay", 8192, nullptr, 1, &g_task, 0);
  return true;
}

'''
s = s.replace(old_begin, new_begin, 1)

# count_frames 不再用
s = s.replace("  g_frames = count_frames();\n", "")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok; LittleFS refs:", s.count("LittleFS"))
