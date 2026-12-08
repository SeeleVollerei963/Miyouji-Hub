import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
if "void tcp_test()" not in s:
    s = s.replace("void http_get_events() {",
"""void tcp_test() {
  const String h = host();
  int colon = h.indexOf(':');
  String ip = colon > 0 ? h.substring(0, colon) : h;
  int port = colon > 0 ? h.substring(colon + 1).toInt() : 8088;
  WiFiClient c;
  c.setTimeout(2);
  Serial.printf("[tcp] 本机=%s 网关=%s 目标=%s:%d\\n",
                WiFi.localIP().toString().c_str(),
                WiFi.gatewayIP().toString().c_str(), ip.c_str(), port);
  uint32_t t0 = millis();
  bool ok = c.connect(ip.c_str(), port, 2000);
  Serial.printf("[tcp] connect %s 用时 %lums\\n", ok ? "成功" : "失败",
                (unsigned long)(millis() - t0));
  if (ok) { c.print("GET /health HTTP/1.0\\r\\n\\r\\n"); c.stop(); }
}

void http_get_events() {""", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tcp_test added")

M = r"watch/src/main.cpp"
m = io.open(M, encoding="utf-8").read()
if 'strcmp(cmd, "t")' not in m:
    m = m.replace('  } else if (!strcmp(cmd, "i")) {',
'''  } else if (!strcmp(cmd, "t")) {
    net::tcp_test();
  } else if (!strcmp(cmd, "i")) {''', 1)
io.open(M, "w", encoding="utf-8", newline="\n").write(m)
print("command t added")
