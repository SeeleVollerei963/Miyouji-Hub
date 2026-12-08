// 跨任务命令队列：BLE 回调 / 网络任务只往这里投递，LVGL 只在 loop 里被动。
#pragma once

#include <stdint.h>

namespace msg {

enum Kind : uint8_t {
  K_NONE = 0,
  K_EVENT,        // a=kind, text=事件文案
  K_VOICE_REPLY,  // text=问句, text2=答复
  K_SKIN,         // a=皮肤下标
  K_TOAST,        // text=提示
  K_PAGE,         // a=页面
  K_EXPR,         // a=表情
  K_VOICE_START,  // 开始录音（BLE 下发）
  K_VOICE_STOP,   // 停止录音并上传
  K_PLAY_WAV,     // p=PSRAM 指针, n=字节数（播放完由 loop 释放）
  K_RESIN,        // n=当前树脂（来自桥）
};

struct Item {
  uint8_t kind = K_NONE;
  uint8_t a = 0;
  int32_t n = 0;
  uintptr_t p = 0;
  char text[48] = "";
  char text2[64] = "";
};

void init();                 // 建队列（setup 里调一次）
bool push(const Item &it);   // 任意任务可调，非阻塞
bool pop(Item &it);          // 只在 loop 里调

// 便捷投递
void event(const char *text, uint8_t kind);
void reply(const char *q, const char *a);
void simple(Kind k, uint8_t a = 0, const char *text = nullptr);
void play_wav(void *buf, uint32_t len);
void resin(int v);

}  // namespace msg
