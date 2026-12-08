# -*- coding: utf-8 -*-
"""A/B 改成 2 段 × 10 分钟：1=AOD 现状，2=面板彻底关掉。拔线自动开始。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("// ---------- 功耗测试（灭屏 2 段 × 5 分钟） ----------")
end = s.find("// ---------- hz <秒>：手动灭屏测试 ----------")
if start < 0:
    start = s.find("// ---------- 功耗 A/B 长测 ----------")
    end = s.find("// ---------- 串口调试台")
assert start > 0 and end > start, (start, end)

new = '''// ---------- 功耗对比（2 段 × 10 分钟，拔线自动开始） ----------
// 段1 = AOD 现状（纯黑底 + 分钟级重绘）
// 段2 = 面板彻底关闭（displayOff）
static int g_ab_stage = 0;
static bool g_ab_armed = false;
static uint32_t g_ab_next = 0;
static const uint32_t AB_STEP_MS = 10u * 60u * 1000u;

static void ab_apply(int stage) {
  switch (stage) {
    case 1:
      enter_aod();
      Serial.println("[pwr] 段1 AOD 现状，10 分钟");
      powerlog::marker("1-aod");
      break;
    case 2:
      Serial.println("[pwr] 段2 面板彻底关闭，10 分钟");
      hw::display(false);
      bgplay::stop();
      net::set_low_power(true);
      setCpuFrequencyMhz(80);
      powerlog::marker("2-panel-off");
      break;
    default:
      break;
  }
}

static void ab_start() {
  g_ab_armed = true;
  g_ab_stage = 0;
  Serial.println("[pwr] 已挂起：拔线后自动跑（段1 AOD 10 分钟 / 段2 灭屏 10 分钟）");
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
    Serial.println("[pwr] 测试结束，恢复");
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
s = s[:start] + new + s[end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ab 2x10min ok")
