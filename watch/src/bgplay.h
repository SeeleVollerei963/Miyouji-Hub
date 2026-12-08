// 背景帧播放：从 LittleFS（或 SD）读 /bg/f_XXXXXX.jpg，用 JPEGDEC 解到 PSRAM 里的
// 410x502 RGB565 缓冲，再交给 LVGL 当背景图。解码和播放都在独立任务里，不占 UI 线程。
#pragma once

#include <stdint.h>

namespace bgplay {

bool begin();          // 挂载文件系统、找帧、初始化解码器
void start_fps(int fps);  // 开播（默认 8fps；0 = 停）
void stop();
bool running();
int frame_count();
const char *source_name();  // "SD" / "flash"
uint32_t frame_ms();   // 上一帧解码耗时

// 由 UI 线程调用：有新帧就拿到指针并返回 true（换背景图必须在 UI 线程做）
bool take_frame(uint16_t **buf);

}  // namespace bgplay
