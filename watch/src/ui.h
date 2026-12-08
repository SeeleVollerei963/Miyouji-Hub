// UI 层：五个页面 + 设置 + 开机自检，全部 LVGL 对象。
#pragma once
#include <lvgl.h>

#include "hw.h"

namespace ui {

enum Page { PAGE_FACE = 0, PAGE_RESIN, PAGE_EVENT, PAGE_SKIN, PAGE_ALARM, PAGE_COUNT };
enum Expr : uint8_t { EXPR_IDLE = 0, EXPR_BLINK, EXPR_HAPPY, EXPR_THINK, EXPR_SLEEPY,
                      EXPR_LISTEN, EXPR_WAVE };

struct EventItem {
  char text[40];
  uint32_t ts;
  uint8_t kind;  // 0 resin / 1 daily / 2 system
};

struct Model {
  // 时间
  hw::Time time;
  bool time_valid = false;

  // 电源
  int battery = -1;
  bool charging = false;

  // 连接
  bool ble_on = true;
  bool ble_conn = false;
  bool wifi_on = true;
  bool wifi_conn = false;

  // 游戏数据
  int resin = 118;
  int resin_max = 200;
  int resin_full_in = 252;  // 秒
  int daily_done = 4;
  int daily_max = 4;
  int steps = 0;
  uint8_t bright_pct = 55;
  uint8_t volume = 60;

  // 皮肤
  int skin = 0;
  int expr = EXPR_IDLE;

  // 事件
  EventItem events[5];
  int event_count = 0;

  // 语音

  // 页面
  int page = PAGE_FACE;
  bool aod = false;

  // 闹钟（一次性的，响过自动关）
  bool alarm_on = false;
  uint8_t alarm_h = 7;
  uint8_t alarm_m = 30;
  bool alarm_fire = false;

  // 通知
  uint8_t unread = 0;
  bool notify = false;
  char notify_text[48] = {0};
  bool settings_open = false;
  bool selftest_open = false;
};

extern Model m;

void init();          // 建页面
void tick();          // 每 loop 调，内部按 200ms 节流刷新
void on_swipe(int dx, int dy);
void set_page(int p);
void set_skin(int s);
void reload_skins();  // SD 皮肤包换了之后重解小人
void set_expr(int e);
void toast(const char *text);
void open_settings(bool on);
  void settings_tap(int y);
void open_selftest(bool on);
void selftest_set(int idx, bool ok);
void push_event(const char *text, uint8_t kind);
void set_voice_reply(const char *q, const char *a);
void set_aod(bool on);

// 动态背景：把 410x502 RGB565 缓冲区换成当前背景图（数据必须在 PSRAM 常驻）
void set_bg_frame(uint16_t *rgb565);
  void set_bright(uint8_t pct);
  void set_power(bool on);
  void set_volume(uint8_t v);

}  // namespace ui
