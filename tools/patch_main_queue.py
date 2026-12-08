# -*- coding: utf-8 -*-
"""main.cpp：接上跨任务命令队列 + AOD 降频。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) include
if '#include "msg.h"' not in s:
    s = s.replace('#include "link.h"', '#include "link.h"\n#include "msg.h"', 1)

# 2) 队列消费器（放在 poll_serial 之前）
DRAIN = """// 把 BLE / 网络任务投递过来的命令在 loop 里落地成 UI 操作（LVGL 只在主循环里被碰）
static void drain_msgs() {
  msg::Item it;
  int guard = 0;
  while (msg::pop(it) && guard++ < 16) {
    switch (it.kind) {
      case msg::K_EVENT:
        ui::push_event(it.text, it.a);
        break;
      case msg::K_VOICE_REPLY:
        ui::set_voice_reply(it.text, it.text2);
        break;
      case msg::K_SKIN:
        ui::set_skin(it.a);
        break;
      case msg::K_TOAST:
        ui::toast(it.text);
        break;
      case msg::K_PAGE:
        ui::set_page(it.a);
        break;
      case msg::K_EXPR:
        ui::set_expr(it.a);
        break;
      case msg::K_RESIN:
        ui::m.resin = it.n;
        break;
      case msg::K_VOICE_START:
        net::request_voice(true);
        break;
      case msg::K_VOICE_STOP:
        net::request_voice(false);
        break;
      case msg::K_PLAY_WAV: {
        uint8_t *buf = (uint8_t *)it.p;
        if (buf) {
          hw::play_wav(buf, (size_t)it.n);
          heap_caps_free(buf);
        }
        break;
      }
      default:
        break;
    }
  }
}

void poll_serial() {"""
if "static void drain_msgs()" not in s:
    s = s.replace("void poll_serial() {", DRAIN, 1)

# 3) setup 里建队列
if "msg::init();" not in s:
    s = s.replace("  net::init();", "  msg::init();\n  net::init();", 1)

# 4) loop 里消费 + AOD 降频
old_ui = """  if (now - last_ui >= 33) {
    last_ui = now;
    ui::tick();
    lv_timer_handler();
  }"""
new_ui = """  drain_msgs();

  // 亮屏 30fps；AOD 降到 2fps，省电也省刷屏（AMOLED 烧屏）
  const uint32_t ui_period = g_hw.screen_on ? 33 : 500;
  if (now - last_ui >= ui_period) {
    last_ui = now;
    ui::tick();
    lv_timer_handler();
  }"""
assert old_ui in s
s = s.replace(old_ui, new_ui)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
