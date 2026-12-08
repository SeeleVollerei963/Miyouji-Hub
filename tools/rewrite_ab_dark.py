# -*- coding: utf-8 -*-
"""重写功耗测试块：2 段 × 5 分钟，段1 灭屏，段2 再停 BLE。"""
import io
import re

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- hw.cpp：加 display 实现 ----------
p = ROOT + r"\hw.cpp"
s = io.open(p, encoding="utf-8").read()
if "g_display_fn" not in s:
    s = s.replace("hw::BrightnessFn g_bright_fn = nullptr;",
                  "hw::BrightnessFn g_bright_fn = nullptr;\nhw::DisplayFn g_display_fn = nullptr;", 1)
    m = re.search(r"void set_brightness_cb\(BrightnessFn fn\) \{ g_bright_fn = fn; \}\n", s)
    assert m, "cb def"
    add = ("\nvoid set_display_cb(DisplayFn fn) { g_display_fn = fn; }\n"
           "void display(bool on) {\n"
           "  if (g_display_fn) g_display_fn(on);\n"
           "}\n")
    s = s[:m.end()] + add + s[m.end():]
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("hw.cpp ok")

# ---------- main.cpp ----------
p = ROOT + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()

if "hw::set_display_cb" not in s:
    m = re.search(r"hw::set_brightness_cb\(.*?\);", s, re.S)
    assert m, "register brightness cb"
    reg = ("\n  hw::set_display_cb([](bool on) {\n"
           "    if (on) g_gfx->displayOn();\n"
           "    else g_gfx->displayOff();\n"
           "  });")
    s = s[:m.end()] + reg + s[m.end():]
    print("register display cb")

start = s.find("// ---------- 功耗 A/B 长测 ----------")
end = s.find("// ---------- 串口调试台")
assert start > 0 and end > start, (start, end)

new_block = '''// ---------- 功耗测试（灭屏 2 段 × 5 分钟） ----------
// 段1：灭屏 + 停背景 + 80MHz + WiFi 关，BLE 仍开
// 段2：再停 BLE 广播；段2 结束自动恢复
static int g_ab_stage = 0;
static bool g_ab_armed = false;
static uint32_t g_ab_next = 0;
static const uint32_t AB_STEP_MS = 5u * 60u * 1000u;

static void ab_apply(int stage) {
  switch (stage) {
    case 1:
      Serial.println("[pwr] 1/2 灭屏 + 停背景 + 80MHz + WiFi 关（BLE 开）");
      hw::display(false);
      bgplay::stop();
      net::set_low_power(true);
      setCpuFrequencyMhz(80);
      powerlog::marker("1-dark-ble-on");
      break;
    case 2:
      Serial.println("[pwr] 2/2 再停 BLE 广播");
      net::adv_stop();
      powerlog::marker("2-dark-no-ble");
      break;
    default:
      break;
  }
}

static void ab_start() {
  g_ab_armed = true;
  g_ab_stage = 0;
  Serial.println("[pwr] 已挂起：拔掉 USB 后自动开始 2 段 × 5 分钟");
}

static void ab_tick() {
  if (g_ab_armed) {
    if (hw::state().vbus) return;
    g_ab_armed = false;
    g_ab_stage = 1;
    g_ab_next = millis() + AB_STEP_MS;
    ab_apply(1);
    return;
  }
  if (!g_ab_stage) return;
  if ((int32_t)(millis() - g_ab_next) < 0) return;
  g_ab_stage++;
  if (g_ab_stage > 2) {
    Serial.println("[pwr] 测试结束，恢复亮屏/背景/WiFi");
    setCpuFrequencyMhz(240);
    hw::display(true);
    hw::set_brightness(88);
    bgplay::start_fps(8);
    net::set_low_power(false);
    powerlog::marker("end");
    g_ab_stage = 0;
    return;
  }
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(g_ab_stage);
}

'''
s = s[:start] + new_block + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp ok")
