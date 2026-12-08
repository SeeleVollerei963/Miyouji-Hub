import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
if "SNTP 同步" not in s:
    old = "  refresh_battery();\n"
    new = """  refresh_battery();

  // SNTP 同步：WiFi 上电后把系统时间写进 RTC（开机时 RTC 可能是 2000 年）
  static bool ntp_done = false;
  if (!ntp_done && m.wifi_conn) {
    time_t nowt = time(nullptr);
    if (nowt > 1700000000) {
      struct tm tmv;
      localtime_r(&nowt, &tmv);
      hw::set_time(&tmv);
      ntp_done = true;
      Serial.printf("[rtc] SNTP 同步 -> %04d-%02d-%02d %02d:%02d\\n",
                    tmv.tm_year + 1900, tmv.tm_mon + 1, tmv.tm_mday, tmv.tm_hour, tmv.tm_min);
    }
  }
"""
    assert old in s
    s = s.replace(old, new, 1)
    s = s.replace('#include "ui.h"', '#include "ui.h"\n#include <time.h>', 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ui.cpp: sntp->rtc sync added")
