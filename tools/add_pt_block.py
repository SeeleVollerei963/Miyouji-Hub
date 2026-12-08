# -*- coding: utf-8 -*-
"""加一个专门的省电测试命令 pt：灭屏(displayOff)+停背景+80MHz+关WiFi，
   4 分钟后停 BLE 广播，8 分钟后恢复。用串口 pt 触发（拔线后自己跑）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "pt_start" in s:
    print("already present")
else:
    block = '''// ---------- 省电测试 pt ----------
static int g_pt_stage = 0;
static uint32_t g_pt_next = 0;
static const uint32_t PT_STEP_MS = 4u * 60u * 1000u;

static void pt_apply(int stage) {
  switch (stage) {
    case 1:
      Serial.println("[pt] 1/2 灭屏 + 停背景 + 80MHz + WiFi 关，BLE 还开着");
      g_play_display_off();
      bgplay::stop();
      net::set_low_power(true);
      setCpuFrequencyMhz(80);
      powerlog::marker("1-dark-ble-on");
      break;
    case 2:
      Serial.println("[pt] 2/2 再停 BLE 广播");
      net::adv_stop();
      powerlog::marker("2-dark-no-ble");
      break;
    default:
      break;
  }
}

static void pt_start() {
  g_pt_armed = true;
  g_pt_stage = 0;
  Serial.println("[pt] 已挂起：拔掉 USB 后自动开始 2 段 × 4 分钟");
}

static void pt_tick() {
  if (g_pt_armed) {
    if (hw::state().vbus) return;
    g_pt_armed = false;
    g_pt_stage = 1;
    g_pt_next = millis() + PT_STEP_MS;
    pt_apply(1);
    return;
  }
  if (!g_pt_stage) return;
  if ((int32_t)(millis() - g_pt_next) < 0) return;
  g_pt_stage++;
  if (g_pt_stage > 2) {
    Serial.println("[pt] 结束，恢复亮屏");
    setCpuFrequencyMhz(240);
    g_play_display_on();
    bgplay::start_fps(8);
    net::set_low_power(false);
    powerlog::marker("end");
    g_pt_stage = 0;
    return;
  }
  g_pt_next = millis() + PT_STEP_MS;
  pt_apply(g_pt_stage);
}

'''
    anchor = "// ---------- 串口调试台"
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)
    s = s.replace("static void ab_start();",
                  "static void ab_start();\nstatic void pt_start();\nstatic void pt_tick();\n"
                  "static bool g_pt_armed = false;\nstatic void g_play_display_off();\nstatic void g_play_display_on();", 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("pt block inserted")
