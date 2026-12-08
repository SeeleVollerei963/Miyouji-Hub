# -*- coding: utf-8 -*-
"""A/B 改成"拔线自动开始"：先把测试挂上，检测到 USB 撤掉（vbus=0）才计时。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

old_start = '''static void ab_start() {
  g_ab_stage = 1;
  g_ab_next = millis() + AB_STEP_MS;
  ab_apply(1);
}'''
new_start = '''static bool g_ab_armed = false;

static void ab_start() {
  // 挂上，等拔掉 USB（vbus=0）再真正开始计时
  g_ab_armed = true;
  g_ab_stage = 0;
  Serial.println("[pwr] AB 已挂起：拔掉 USB 后自动开始 3 段 × 10 分钟");
}'''
assert old_start in s
s = s.replace(old_start, new_start, 1)

old_tick = '''static void ab_tick() {
  if (!g_ab_stage) return;'''
new_tick = '''static void ab_tick() {
  if (g_ab_armed) {
    if (hw::state().vbus) return;  // 还插着电，等拔线
    g_ab_armed = false;
    g_ab_stage = 1;
    g_ab_next = millis() + AB_STEP_MS;
    ab_apply(1);
    return;
  }
  if (!g_ab_stage) return;'''
assert old_tick in s
s = s.replace(old_tick, new_tick, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ab armed-on-unplug ok")
