import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old = """  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};
  int rnd_rc = ble_hs_id_set_rnd((uint8_t *)rnd_addr);
  Serial.printf("[ble] set_rnd rc=%d\\n", rnd_rc);
  if (rnd_rc == 0) {
    NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_RANDOM);
    Serial.println("[ble] 使用固定随机地址");
  } else {
    NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_PUBLIC);
    Serial.println("[ble] 设不了固定随机地址，回退公共地址");
  }"""
new = """  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};
  NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_RANDOM);   // 先切到随机类型
  int rnd_rc = ble_hs_id_set_rnd((uint8_t *)rnd_addr);
  Serial.printf("[ble] set_rnd rc=%d\\n", rnd_rc);
  if (rnd_rc == 0) {
    Serial.println("[ble] 使用固定随机地址");
  } else {
    NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_PUBLIC);
    Serial.println("[ble] 设不了固定随机地址，回退公共地址");
  }"""
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("set type before rnd")
