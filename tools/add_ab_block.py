# -*- coding: utf-8 -*-
"""把 A/B 长测的状态机真正插到 main.cpp 里（上一次锚点没匹配）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "static void ab_apply(" not in s:
    block = '''// ---------- 功耗 A/B 长测 ----------
// 一次拔线跑 3 段 × 15 分钟，逐段关掉可疑负载，看电量下降速率怎么变。
static int g_ab_stage = 0;
static uint32_t g_ab_next = 0;
static const uint32_t AB_STEP_MS = 15u * 60u * 1000u;

static void ab_apply(int stage) {
  switch (stage) {
    case 1:
      Serial.println("[pwr] AB 1/3 现状：WiFi 关、80MHz、背景停");
      powerlog::marker("1-baseline");
      break;
    case 2:
      Serial.println("[pwr] AB 2/3 关屏：亮度 0");
      hw::set_brightness(0);
      powerlog::marker("2-screen-off");
      break;
    case 3:
      Serial.println("[pwr] AB 3/3 停 BLE 广播");
      net::adv_stop();
      powerlog::marker("3-no-ble");
      break;
    default:
      break;
  }
}

static void ab_start() {
  g_ab_stage = 1;
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(1);
}

static void ab_tick() {
  if (!g_ab_stage) return;
  if ((int32_t)(millis() - g_ab_next) < 0) return;
  g_ab_stage++;
  if (g_ab_stage > 3) {
    Serial.println("[pwr] AB 结束，插 USB 跑 tools/power_report.py");
    powerlog::marker("end");
    g_ab_stage = 0;
    return;
  }
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(g_ab_stage);
}

'''
    anchor = "// ---------- 串口调试台"
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("AB block inserted before serial console")
else:
    print("already present")
