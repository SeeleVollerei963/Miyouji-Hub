import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old = '    Serial.printf("[ble] 已连接 handle=%d\\n", g_conn);'
new = ('    Serial.printf("[ble] 已连接 handle=%d mtu=%d interval=%.2fms timeout=%dms\\n",\n'
       '                  g_conn, info.getMTU(), info.getConnInterval() * 1.25f, info.getConnTimeout() * 10);')
assert old in s
s = s.replace(old, new, 1)
old2 = '    Serial.println("[net] BLE 断开 → 启用 WiFi 桥");'
new2 = ('    Serial.printf("[net] BLE 断开（reason=0x%02x）→ 启用 WiFi 桥\\n", reason);')
if old2 in s:
    s = s.replace(old2, new2, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("connect logging added")
