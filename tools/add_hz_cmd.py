# -*- coding: utf-8 -*-
"""加 hz <秒>：手动灭屏 N 秒（displayOff + 80MHz + WiFi 关 + 停背景），到期自动恢复。
用于把"面板到底吃多少"一次测清楚。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "hz_until_ms" in s:
    print("already")
else:
    block = '''// ---------- hz <秒>：手动灭屏测试 ----------
static uint32_t g_hz_until = 0;

static void hz_begin(int sec) {
  if (sec <= 0) sec = 600;
  g_hz_until = millis() + (uint32_t)sec * 1000u;
  hw::display(false);
  bgplay::stop();
  net::set_low_power(true);
  setCpuFrequencyMhz(80);
  powerlog::marker("hz-dark");
  Serial.printf("[hz] 灭屏 %d 秒（屏幕黑了是正常的），到期自动恢复\\n", sec);
}

static void hz_tick() {
  if (!g_hz_until) return;
  if ((int32_t)(millis() - g_hz_until) < 0) return;
  g_hz_until = 0;
  setCpuFrequencyMhz(240);
  hw::display(true);
  hw::set_brightness(88);
  bgplay::start_fps(8);
  net::set_low_power(false);
  powerlog::marker("hz-restore");
  Serial.println("[hz] 已恢复亮屏");
}

'''
    anchor = "// ---------- 串口调试台"
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)
    s = s.replace("static void ab_start();",
                  "static void ab_start();\nstatic void hz_begin(int sec);\nstatic void hz_tick();", 1)
    s = s.replace("  ab_tick();", "  ab_tick();\n  hz_tick();", 1)
    # 串口命令：在 'a' 处理旁边加 'hz'
    old = "    ab_start();"
    assert old in s
    s = s.replace(old, "    ab_start();\n  } else if (cmd && strcmp(cmd, \"hz\") == 0) {\n    hz_begin(arg ? atoi(arg) : 600);", 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("hz command added")
