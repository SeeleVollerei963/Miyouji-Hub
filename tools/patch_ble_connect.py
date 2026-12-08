import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()

old = """    g_conn = info.getConnHandle();
    g_ble_conn = true;
    wifi_suspend();  // 通知优先走 BLE，WiFi 让位
    notify_ui("{\\"t\\":\\"hello\\",\\"fw\\":\\"1.0.0\\"}");"""
new = """    g_conn = info.getConnHandle();
    g_ble_conn = true;
    // 注意：不要在 BLE 回调里做 WiFi.disconnect(true)——它会阻塞 NimBLE host task，
    // 导致手机端服务发现迟迟完不成、一直卡在"连接中"。交给 net::poll() 下一拍处理。
    g_wifi_force_until = 0;
    NimBLEDevice::startAdvertising();  // 允许多个 central 连入（NimBLE 默认 3 路）
    Serial.printf("[ble] 已连接 handle=%d\\n", g_conn);
    notify_ui("{\\"t\\":\\"hello\\",\\"fw\\":\\"1.0.0\\"}");"""
assert old in s, "onConnect anchor"
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("onConnect: no blocking wifi_suspend + startAdvertising")
