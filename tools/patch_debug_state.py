import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
s = p.read_text(encoding="utf-8", errors="replace")

# 1) 每次按键事件打印一行，便于从日志确认真凶
anchor = "      case hw::BTN_PWR_LONG:"
if anchor in s and "[key] pwr_long" not in s:
    s = s.replace(anchor, '      case hw::BTN_PWR_LONG:\n        Serial.println("[key] pwr_long -> open_settings");', 1)

# 2) 每秒打印一次浮层状态 + 直接电平
anchor2 = "    net::status(ui::m.ble_conn, ui::m.wifi_conn);"
if anchor2 in s and "[ui] settings=" not in s:
    s = s.replace(anchor2,
        '    Serial.printf("[ui] settings=%d self=%d page=%d boot=%d pwr=%d\\n",\n'
        '                  (int)ui::m.settings_open, (int)ui::m.selftest_open, (int)ui::m.page,\n'
        '                  digitalRead(BTN_BOOT), digitalRead(BTN_PWR));\n' + anchor2, 1)

p.write_text(s, encoding="utf-8")
print("patched: key log + ui state log")
