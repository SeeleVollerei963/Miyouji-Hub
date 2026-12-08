import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()

old = """void set_low_power(bool on) {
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
}"""
new = """void set_low_power(bool on) {
  if (on == g_low_power) return;
  g_low_power = on;
  if (on) {
    // 熄屏不再整条关掉 WiFi：BLE 断开时通知要靠 WiFi 桥送达，
    // 只把射频压到省电模式，并把轮询间隔放长。
    Serial.println("[pwr] AOD 低功耗：WiFi 进入省电模式");
    WiFi.setSleep(WIFI_PS_MAX_MODEM);
    g_poll_gap = 120000;
  } else {
    Serial.println("[pwr] 唤醒：恢复 WiFi 常规模式");
    WiFi.setSleep(WIFI_PS_MIN_MODEM);
    g_poll_gap = 60000;
    g_next_wifi_try = millis();  // 立刻尝试连一次
  }
}"""
assert old in s
s = s.replace(old, new, 1)

s = s.replace("uint32_t g_next_wifi_try = 0;", "uint32_t g_next_wifi_try = 0;\nuint32_t g_poll_gap = 60000;", 1)

old2 = """  } else if (!g_low_power && (int32_t)(now - g_next_wifi_try) >= 0) {
    g_next_wifi_try = now + 30000;"""
new2 = """  } else if ((int32_t)(now - g_next_wifi_try) >= 0) {
    g_next_wifi_try = now + g_poll_gap;"""
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("AOD keeps WiFi (PS_MAX_MODEM), poll gap 120s")
