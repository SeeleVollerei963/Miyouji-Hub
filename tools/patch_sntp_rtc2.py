import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
old = """      struct tm tmv;
      localtime_r(&nowt, &tmv);
      hw::set_time(&tmv);
      ntp_done = true;
      Serial.printf("[rtc] SNTP 同步 -> %04d-%02d-%02d %02d:%02d\\n",
                    tmv.tm_year + 1900, tmv.tm_mon + 1, tmv.tm_mday, tmv.tm_hour, tmv.tm_min);"""
new = """      struct tm tmv;
      localtime_r(&nowt, &tmv);
      hw::Time tt{};
      tt.year = tmv.tm_year + 1900;
      tt.month = tmv.tm_mon + 1;
      tt.day = tmv.tm_mday;
      tt.hour = tmv.tm_hour;
      tt.minute = tmv.tm_min;
      tt.second = tmv.tm_sec;
      hw::rtc_set(tt);
      ntp_done = true;
      Serial.printf("[rtc] SNTP 同步 -> %04d-%02d-%02d %02d:%02d\\n",
                    tt.year, tt.month, tt.day, tt.hour, tt.minute);"""
assert old in s
io.open(P, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))
print("fixed")
