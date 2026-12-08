import io

P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 前置声明（ServerCB 在 start_wifi/start_ble 之前）
anchor = "class ServerCB : public NimBLEServerCallbacks {"
assert anchor in s
s = s.replace(anchor, "void start_wifi();\nvoid stop_wifi();\n\n" + anchor, 1)

# 2) onConnect：BLE 连上就关 WiFi
old = """    g_conn = info.getConnHandle();
    g_ble_conn = true;
    notify_ui("{\\"t\\":\\"hello\\",\\"fw\\":\\"1.0.0\\"}");"""
new = """    g_conn = info.getConnHandle();
    g_ble_conn = true;
    stop_wifi();  // 通知优先走 BLE，WiFi 让位
    notify_ui("{\\"t\\":\\"hello\\",\\"fw\\":\\"1.0.0\\"}");"""
assert old in s
s = s.replace(old, new, 1)

# 3) onDisconnect：BLE 断开才启用 WiFi 桥
old2 = """    g_ble_conn = false;
    g_conn = 0;
    NimBLEDevice::startAdvertising();"""
new2 = """    g_ble_conn = false;
    g_conn = 0;
    NimBLEDevice::startAdvertising();
    Serial.println("[net] BLE 断开 → 启用 WiFi 桥");
    g_next_wifi_try = millis();"""
assert old2 in s
s = s.replace(old2, new2, 1)

# 4) stop_wifi 实现 + poll 里的通道选择
old3 = """void set_low_power(bool on) {"""
new3 = """void stop_wifi() {
  if (!g_wifi_started) return;
  Serial.println("[net] BLE 在线：关闭 WiFi");
  WiFi.disconnect(true, false);
  WiFi.mode(WIFI_OFF);
  g_wifi_started = false;
  g_wifi_conn = false;
}

void set_low_power(bool on) {"""
assert old3 in s
s = s.replace(old3, new3, 1)

old4 = """  // WiFi 重试：统一 30s 计时，未配网只提示一次
  if (!g_low_power && (int32_t)(now - g_next_wifi_try) >= 0) {"""
new4 = """  // 通道优先级：BLE 在线 → 只走 BLE；BLE 断开 → 才起 WiFi 桥
  if (g_ble_conn) {
    stop_wifi();
  } else if (!g_low_power && (int32_t)(now - g_next_wifi_try) >= 0) {"""
assert old4 in s
s = s.replace(old4, new4, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("link.cpp: BLE 优先 / WiFi 兜底")
