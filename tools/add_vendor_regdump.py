import io
p = r"esp_test/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
if "regdump" not in s:
    s = s.replace('  Serial.printf("[test] canon %u bytes', '''  for (int r = 0; r < 0x50; r++) {
    uint8_t v = 0;
    i2cRead(ES8311_ADDRRES_0, r, &v, 1);
    Serial.printf("[reg] 0x%02X=0x%02X\\n", r, v);
  }
  Serial.printf("[test] canon %u bytes''')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("vendor dump added")
