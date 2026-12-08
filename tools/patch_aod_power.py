# -*- coding: utf-8 -*-
"""AOD 低功耗策略：关 WiFi、降频到 80MHz、触摸 50ms 轮询、UI 1s。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# ---------- link.h ----------
p = ROOT + r"\link.h"
s = io.open(p, encoding="utf-8").read()
if "set_low_power" not in s:
    s = s.replace("void poll();", "void poll();\n\n// AOD 低功耗：关掉 WiFi 射频与重连计时；唤醒时再打开\nvoid set_low_power(bool on);\nbool low_power();", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("link.h ok")

# ---------- link.cpp ----------
p = ROOT + r"\link.cpp"
s = io.open(p, encoding="utf-8").read()

if "g_low_power" not in s:
    # 状态位
    s = s.replace("bool g_wifi_started", "bool g_low_power = false;\nbool g_wifi_started", 1)

    # poll 里的重连逻辑：低功耗时直接跳过
    old = """  if ((int32_t)(now - g_next_wifi_try) >= 0) {
    g_next_wifi_try = now + 30000;
    if (!g_wifi_started) {"""
    new = """  if (!g_low_power && (int32_t)(now - g_next_wifi_try) >= 0) {
    g_next_wifi_try = now + 30000;
    if (!g_wifi_started) {"""
    assert old in s
    s = s.replace(old, new, 1)

    # 实现
    impl = '''
void set_low_power(bool on) {
  if (on == g_low_power) return;
  g_low_power = on;
  if (on) {
    Serial.println("[pwr] AOD 低功耗：关 WiFi 射频");
    WiFi.disconnect(true, false);
    WiFi.mode(WIFI_OFF);
    g_wifi_conn = false;
  } else {
    Serial.println("[pwr] 唤醒：恢复 WiFi");
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(WIFI_PS_MIN_MODEM);
    g_next_wifi_try = millis();  // 立刻尝试连一次
  }
}

bool low_power() { return g_low_power; }

'''
    s = s.replace("void poll() {", impl + "void poll() {", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("link.cpp ok")

# ---------- main.cpp ----------
p = ROOT + r"\main.cpp"
s = io.open(p, encoding="utf-8").read()

if "setCpuFrequencyMhz(80)" not in s:
    old = """  bgplay::stop();  // AOD 不跑解码任务，省电也省 PSRAM 带宽"""
    new = """  bgplay::stop();  // AOD 不跑解码任务，省电也省 PSRAM 带宽
  net::set_low_power(true);       // 关 WiFi 射频：待机时它是最耗电的一块
  setCpuFrequencyMhz(80);         // 240MHz -> 80MHz，LVGL 1fps 足够"""
    assert old in s
    s = s.replace(old, new, 1)

    old2 = """    if (bgplay::frame_count() > 0) bgplay::start_fps(8);  // 亮屏恢复动态背景"""
    new2 = """    net::set_low_power(false);      // 恢复 WiFi
    setCpuFrequencyMhz(240);
    if (bgplay::frame_count() > 0) bgplay::start_fps(8);  // 亮屏恢复动态背景"""
    assert old2 in s
    s = s.replace(old2, new2, 1)

    # 触摸轮询：AOD 时降到 50ms
    old3 = """  if ((now_ms - last_poll) < 8) {"""
    new3 = """  if ((now_ms - last_poll) < (g_hw.screen_on ? 8u : 50u)) {"""
    assert old3 in s
    s = s.replace(old3, new3, 1)

    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("main.cpp ok")
