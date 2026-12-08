import io, re
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
# 状态栏去掉蓝牙文字（BLE 已移除），WiFi 文字仍在
s = s.replace("  text(g_status, T_BLE, F_SM, C_SUB, 54, 28);",
              "  // BLE 已移除，状态栏不再显示蓝牙")
# 设置页第 0 行改为“无线”信息，避免空白行
s = s.replace("static const char *rows[] = {T_BLE, T_WIFI,",
              "static const char *rows[] = {T_WIFI, T_WIFI,")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp: ble label removed")

L = r"watch/src/link.cpp"
t = io.open(L, encoding="utf-8").read()
if "configTime(" not in t:
    t = t.replace('Serial.println("[wifi] up");',
                  'Serial.println("[wifi] up");\n      configTime(8 * 3600, 0, "ntp.aliyun.com", "pool.ntp.org");',
                  1)
    if "configTime(" not in t:
        t = t.replace('Serial.printf("[wifi] up %s\\n"',
                      'configTime(8 * 3600, 0, "ntp.aliyun.com", "pool.ntp.org");\n      Serial.printf("[wifi] up %s\\n"',
                      1)
io.open(L, "w", encoding="utf-8", newline="\n").write(t)
print("link.cpp: sntp", "configTime(" in t)
