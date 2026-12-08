# -*- coding: utf-8 -*-
"""AOD 进入 light sleep：灭屏后 CPU 睡、每 2 秒醒一次轮询触摸与分钟。
   - AOD 期间停 BLE 广播（射频断电），唤醒后恢复
   - 串口 sl 0/1 可临时关闭/开启，便于对照"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "watch_light_sleep" in s:
    print("already")
else:
    # 1) include
    s = s.replace('#include "ota.h"', '#include "ota.h"\n#include <esp_sleep.h>', 1)

    # 2) enter_aod 里停广播
    s = s.replace("  ui::set_aod(true);\n  sd_release();",
                  "  ui::set_aod(true);\n  sd_release();\n"
                  "  net::adv_stop();  // 射频断电前先停广播，醒来再开\n", 1)

    # 3) wake_screen 里恢复广播
    s = s.replace("    sd_restore();\n    powerlog::flush();",
                  "    sd_restore();\n    powerlog::flush();\n    net::adv_start();", 1)

    # 4) 睡眠循环
    block = '''// ---------- AOD light sleep ----------
static bool g_sleepy = true;

static void watch_light_sleep() {
  if (!g_sleepy || !g_aod || g_hw.screen_on) return;
  if (ui::m.ble_conn) return;  // 连着手机时不睡，免得断连

  static uint32_t last_action = 0;
  const uint32_t now = millis();
  if (last_action == 0) { last_action = now; return; }
  if (now - last_action < 1200) return;  // 最近有动作，先别睡

  esp_sleep_enable_timer_wakeup(2000ULL * 1000ULL);
  esp_light_sleep_start();  // 醒来从这里继续；millis() 会跳过睡眠时长
  last_action = millis();

  // 醒来第一件事：把触摸状态拉一次（2 秒延迟可接受）
  ui::tick();
}

'''
    anchor = "// ---------- hz <秒>：手动灭屏测试 ----------"
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)

    # 5) loop 里调用（放在 hz_tick 之后）
    s = s.replace("  ab_tick();\n  hz_tick();", "  ab_tick();\n  hz_tick();\n  watch_light_sleep();", 1)

    # 6) 串口 sl 命令
    s = s.replace('    } else if (!strcmp(cmd, "pr")) {',
                  '    } else if (!strcmp(cmd, "sl")) {\n'
                  '      g_sleepy = !(arg && atoi(arg) == 0);\n'
                  '      Serial.printf("[sl] light sleep = %d\\n", g_sleepy ? 1 : 0);\n'
                  '    } else if (!strcmp(cmd, "pr")) {', 1)

    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("light sleep wired")
