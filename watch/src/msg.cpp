// 跨任务命令队列实现：FreeRTOS 队列，16 条，定长结构体，不分配堆。
#include "msg.h"

#include <Arduino.h>
#include <string.h>

namespace msg {
namespace {

QueueHandle_t g_q = nullptr;
constexpr int Q_LEN = 16;

void copy_str(char *dst, size_t n, const char *src) {
  if (!dst || n == 0) return;
  if (!src) {
    dst[0] = 0;
    return;
  }
  strncpy(dst, src, n - 1);
  dst[n - 1] = 0;
}

}  // namespace

void init() {
  if (!g_q) g_q = xQueueCreate(Q_LEN, sizeof(Item));
}

bool push(const Item &it) {
  if (!g_q) return false;
  return xQueueSend(g_q, &it, 0) == pdTRUE;
}

bool pop(Item &it) {
  if (!g_q) return false;
  return xQueueReceive(g_q, &it, 0) == pdTRUE;
}

void event(const char *text, uint8_t kind) {
  Item it;
  it.kind = K_EVENT;
  it.a = kind;
  copy_str(it.text, sizeof(it.text), text);
  push(it);
}

void reply(const char *q, const char *a) {
  Item it;
  it.kind = K_VOICE_REPLY;
  copy_str(it.text, sizeof(it.text), q);
  copy_str(it.text2, sizeof(it.text2), a);
  push(it);
}

void simple(Kind k, uint8_t a, const char *text) {
  Item it;
  it.kind = k;
  it.a = a;
  if (text) copy_str(it.text, sizeof(it.text), text);
  push(it);
}

void play_wav(void *buf, uint32_t len) {
  Item it;
  it.kind = K_PLAY_WAV;
  it.p = (uintptr_t)buf;
  it.n = (int32_t)len;
  push(it);
}

void resin(int v) {
  Item it;
  it.kind = K_RESIN;
  it.n = v;
  push(it);
}

}  // namespace msg
