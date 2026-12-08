# -*- coding: utf-8 -*-
"""彻底去掉 BLE：不再初始化 NimBLE，WiFi 常连、通知只走桥。"""

import io
import re

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) start_ble 整体变成空实现（保留函数，避免 init 调用点报错）
i = s.find("void start_ble() {")
j = s.find("\n}\n", i)
assert i > 0 and j > i
s = s[:i] + "void start_ble() {\n  // BLE 已移除：通知只走 WiFi 桥\n  g_ble_started = true;\n}" + s[j + 2:]

# 2) poll 里去掉「BLE 在线就关 WiFi」的分支，改成只剩 WiFi 重连
old = """  const bool force_wifi = (int32_t)(g_wifi_force_until - now) > 0;
  if (g_ble_conn && !force_wifi) {
    wifi_suspend();
  } else if ((int32_t)(now - g_next_wifi_try) >= 0) {"""
new = """  if ((int32_t)(now - g_next_wifi_try) >= 0) {"""
assert old in s
s = s.replace(old, new, 1)

# 3) 心跳只走 WiFi
s = s.replace("if (g_ble_conn && (int32_t)(now - g_next_heartbeat) > 0) {",
              "if (g_wifi_conn && (int32_t)(now - g_next_heartbeat) > 0) {")

# 4) status 上报里 ble 恒 false
s = s.replace("ble_conn = g_ble_conn;", "ble_conn = false;  // BLE 已移除")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("link.cpp: BLE removed")

M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
m = io.open(M, encoding="utf-8").read()
for pat in ['  } else if (!strcmp(cmd, "adv")) {\n',
            '  } else if (!strcmp(cmd, "advr")) {\n']:
    pass
m = re.sub(r'\} else if \(!strcmp\(cmd, "adv"\)\) \{[^}]*\}\n', "", m)
m = re.sub(r'\} else if \(!strcmp\(cmd, "advr"\)\) \{[^}]*\}\n', "", m)
io.open(M, "w", encoding="utf-8", newline="\n").write(m)
print("main.cpp: adv/advr removed")
