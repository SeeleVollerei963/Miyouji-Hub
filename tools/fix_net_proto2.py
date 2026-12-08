import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace("namespace net {\n\nvoid start_wifi();\nvoid wifi_suspend();\n", "namespace net {\n", 1)

fn = """void wifi_suspend() {
  if (!g_wifi_started) return;
  Serial.println("[net] BLE 在线：关闭 WiFi");
  WiFi.disconnect(true, false);
  WiFi.mode(WIFI_OFF);
  g_wifi_started = false;
  g_wifi_conn = false;
}

"""
assert fn in s
s = s.replace(fn, "", 1)
s = s.replace("}  // namespace\n", fn + "}  // namespace\n", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("wifi_suspend moved into anon namespace")
