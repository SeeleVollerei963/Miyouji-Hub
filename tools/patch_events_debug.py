import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
# 失败路径打出 code，便于定位
s = s.replace("""  const int code = http.GET();
  if (code != 200) {
    http.end();
    return;
  }""",
"""  const int code = http.GET();
  if (code != 200) {
    Serial.printf("[events] GET 失败 code=%d\\n", code);
    http.end();
    return;
  }""", 1)
# 用 HTTP 的 Date 头同步 RTC（NTP 可能被网关挡）
s = s.replace("""  String body = http.getString();
  http.end();""",
"""  String dateHdr = http.header("Date");
  String body = http.getString();
  http.end();

  // 用响应头 Date 同步 RTC（不依赖 NTP）
  if (dateHdr.length() > 20) {
    static bool rtc_synced = false;
    if (!rtc_synced) {
      struct tm tm;
      memset(&tm, 0, sizeof(tm));
      if (strptime(dateHdr.c_str(), "%a, %d %b %Y %H:%M:%S", &tm)) {
        tm.tm_isdst = 0;
        time_t t = mktime(&tm);            // GMT
        t += 8 * 3600;                     // 东八区
        struct tm lt;
        localtime_r(&t, &lt);
        hw::Time tt{};
        tt.year = lt.tm_year + 1900;
        tt.month = lt.tm_mon + 1;
        tt.day = lt.tm_mday;
        tt.hour = lt.tm_hour;
        tt.minute = lt.tm_min;
        tt.second = lt.tm_sec;
        if (tt.year >= 2024) {
          hw::rtc_set(tt);
          rtc_synced = true;
          Serial.printf("[rtc] 用 HTTP Date 同步 -> %04d-%02d-%02d %02d:%02d\\n",
                        tt.year, tt.month, tt.day, tt.hour, tt.minute);
        }
      }
    }
  }""", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("events debug + rtc-from-date done")
