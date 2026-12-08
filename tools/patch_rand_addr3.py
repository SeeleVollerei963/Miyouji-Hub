import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old = ("  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};\n"
       "  if (ble_hs_id_set_rnd((uint8_t *)rnd_addr) == 0) {\n")
new = ("  static const uint8_t rnd_addr[6] = {0xC4, 0x3B, 0x7E, 0x11, 0x5C, 0x8A};\n"
       "  ble_hs_util_ensure_addr(0);\n"
       "  int rnd_rc = ble_hs_id_set_rnd((uint8_t *)rnd_addr);\n"
       "  Serial.printf(\"[ble] set_rnd rc=%d\\n\", rnd_rc);\n"
       "  if (rnd_rc == 0) {\n")
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ensure_addr + rc log")
