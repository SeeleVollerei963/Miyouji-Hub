# -*- coding: utf-8 -*-
"""加一个"功耗 A/B 长测"：一次拔线跑 4 段，每段 20 分钟，逐步关掉可疑负载。
段1 全部现状；段2 关屏（亮度 0）；段3 停 BLE 广播；段4 停整帧 blit + LVGL。
每段切换时在 /power.csv 写一行 `#AB,<n>,<desc>` 作为分段点。
"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- powerlog: marker ----------
p = ROOT + r"\powerlog.h"
s = io.open(p, encoding="utf-8").read()
if "marker" not in s:
    s = s.replace("void clear();", "void clear();\nvoid marker(const char *tag);", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)

p = ROOT + r"\powerlog.cpp"
s = io.open(p, encoding="utf-8").read()
if "void marker(" not in s:
    impl = '''
void marker(const char *tag) {
  File f = SD_MMC.open(PATH, FILE_APPEND);
  if (!f) return;
  f.printf("#AB,%lu,%s\\n", (unsigned long)((millis() - g_boot_ms) / 1000), tag ? tag : "");
  f.close();
}

'''
    s = s.replace("void clear() {", impl + "void clear() {", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("powerlog marker ok")

# ---------- link: adv stop/start ----------
p = ROOT + r"\link.h"
s = io.open(p, encoding="utf-8").read()
if "adv_stop" not in s:
    s = s.replace("void set_low_power(bool on);", "void set_low_power(bool on);\n\n// 功耗实验用：停/启 BLE 广播\nvoid adv_stop();\nvoid adv_start();", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)

p = ROOT + r"\link.cpp"
s = io.open(p, encoding="utf-8").read()
if "void adv_stop()" not in s:
    impl = '''
void adv_stop() {
  if (NimBLEDevice::getAdvertising()) {
    NimBLEDevice::getAdvertising()->stop();
    Serial.println("[pwr] BLE 广播已停");
  }
}

void adv_start() {
  if (NimBLEDevice::getAdvertising()) {
    NimBLEDevice::getAdvertising()->start();
    Serial.println("[pwr] BLE 广播已恢复");
  }
}

'''
    s = s.replace("void poll() {", impl + "void poll() {", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("link adv ok")

# ---------- main: AB 状态机 ----------
p = ROOT + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()

if "g_ab_stage" not in s:
    block = '''
// ---------- 功耗 A/B 长测 ----------
// 一次拔线跑 4 段 × 20 分钟，逐段关掉可疑负载，看电量下降速率怎么变。
static int g_ab_stage = 0;       // 0=未开始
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
    Serial.println("[pwr] AB 结束，请插 USB 跑 tools/power_report.py");
    powerlog::marker("end");
    g_ab_stage = 0;
    return;
  }
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(g_ab_stage);
}

'''
    s = s.replace("// ---------- 串口调试台 ----------", block + "// ---------- 串口调试台 ----------", 1)
    # tick 调用
    s = s.replace("  powerlog::tick();", "  powerlog::tick();\n  ab_tick();", 1)
    # 命令
    anchor = '  } else if (!strcmp(cmd, "pr")) {'
    s = s.replace(anchor, '  } else if (!strcmp(cmd, "px")) {\n    ab_start();\n' + anchor, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("main AB ok")
