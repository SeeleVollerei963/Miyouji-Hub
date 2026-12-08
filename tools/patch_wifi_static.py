import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old = """  WiFi.mode(WIFI_STA);
  WiFi.setSleep(WIFI_PS_MIN_MODEM);
  WiFi.setAutoReconnect(true);
  WiFi.begin(ssid.c_str(), pwd.c_str());"""
new = """  WiFi.mode(WIFI_STA);
  // 省电会挂起收包，导致能连上但 TCP 不通 → 关掉
  WiFi.setSleep(WIFI_PS_NONE);
  WiFi.setAutoReconnect(true);
  // 固定 IP：避开 DHCP 租约冲突（.15 出现过 ARP 有、TCP 不通）
  if (!WiFi.config(IPAddress(192, 168, 1, 66), IPAddress(192, 168, 1, 1),
                   IPAddress(255, 255, 255, 0), IPAddress(192, 168, 1, 1))) {
    Serial.println("[wifi] 静态 IP 配置失败，回退 DHCP");
  }
  WiFi.begin(ssid.c_str(), pwd.c_str());"""
assert old in s
io.open(P, "w", encoding="utf-8", newline="\n").write(s.replace(old, new, 1))
print("start_wifi: PS_NONE + static .66")
