import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old = ("  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};\n"
       "  ble_hs_id_set_rnd((uint8_t *)rnd_addr);\n"
       "  NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_RANDOM);\n")
new = ("  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};\n"
       "  if (ble_hs_id_set_rnd((uint8_t *)rnd_addr) == 0) {\n"
       "    NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_RANDOM);\n"
       "    Serial.println(\"[ble] 使用固定随机地址\");\n"
       "  } else {\n"
       "    NimBLEDevice::setOwnAddrType(BLE_OWN_ADDR_PUBLIC);\n"
       "    Serial.println(\"[ble] 设不了固定随机地址，回退公共地址\");\n"
       "  }\n")
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("fallback added")
