import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 失败时 3 秒后重试（首次连上 WiFi 常失败）
s = s.replace("""    Serial.printf("[events] GET 失败 code=%d\\n", code);
    http.end();
    return;""",
"""    Serial.printf("[events] GET 失败 code=%d，3 秒后重试\\n", code);
    http.end();
    g_next_events_check = millis() + 3000;
    return;""", 1)

# 2) 用桥返回的 now（epoch）写 RTC
s = s.replace("""  JsonDocument doc;
  if (deserializeJson(doc, body)) return;""",
"""  JsonDocument doc;
  if (deserializeJson(doc, body)) return;

  // 桥带了服务器时间 → 直接写 RTC（不依赖 NTP / Date 头）
  long nowEpoch = doc["now"] | 0L;
  if (nowEpoch > 1700000000L) {
    time_t t = (time_t)nowEpoch + 8 * 3600;   // 东八区
    struct tm lt;
    localtime_r(&t, &lt);
    hw::Time tt{};
    tt.year = lt.tm_year + 1900;
    tt.month = lt.tm_mon + 1;
    tt.day = lt.tm_mday;
    tt.hour = lt.tm_hour;
    tt.minute = lt.tm_min;
    tt.second = lt.tm_sec;
    if (ui::m.now_year < 2024) {
      hw::rtc_set(tt);
      Serial.printf("[rtc] 桥时间同步 -> %04d-%02d-%02d %02d:%02d\\n",
                    tt.year, tt.month, tt.day, tt.hour, tt.minute);
    }
  }""", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("link.cpp patched")
