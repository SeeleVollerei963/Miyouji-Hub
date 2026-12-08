import io
p = r"watch/src/link.cpp"
s = io.open(p, encoding="utf-8").read()

# 1) 收到 WiFi 凭据后，给 30 秒窗口允许 WiFi 起来（即使 BLE 还连着）
old = """  } else if (strcmp(t, "wifi") == 0) {
    if (!g_wifi_req) {"""
new = """  } else if (strcmp(t, "wifi") == 0) {
    g_wifi_force_until = millis() + 30000;  // 下发后 30 秒内允许 WiFi 起来，别被 BLE 优先立刻压掉
    if (!g_wifi_req) {"""
assert old in s
s = s.replace(old, new, 1)

# 2) 声明这个全局
old2 = "void wifi_suspend();"
new2 = "void wifi_suspend();\nuint32_t g_wifi_force_until = 0;"
assert old2 in s
s = s.replace(old2, new2, 1)

# 3) poll 里的优先级判断加窗口例外
old3 = """  if (g_ble_conn) {
    wifi_suspend();
  } else if ((int32_t)(now - g_next_wifi_try) >= 0) {"""
new3 = """  const bool force_wifi = (int32_t)(g_wifi_force_until - now) > 0;
  if (g_ble_conn && !force_wifi) {
    wifi_suspend();
  } else if ((int32_t)(now - g_next_wifi_try) >= 0) {"""
assert old3 in s
s = s.replace(old3, new3, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wifi push window added")
