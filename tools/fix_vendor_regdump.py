import io
p = r"esp_test/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""  for (int r = 0; r < 0x50; r++) {
    uint8_t v = 0;
    i2cRead(ES8311_ADDRRES_0, r, &v, 1);
    Serial.printf("[reg] 0x%02X=0x%02X\\n", r, v);
  }""",
"""  for (int r = 0; r < 0x50; r++) {
    Wire.beginTransmission(ES8311_ADDRRES_0);
    Wire.write((uint8_t)r);
    Wire.endTransmission(false);
    Wire.requestFrom((int)ES8311_ADDRRES_0, 1);
    int v = Wire.available() ? Wire.read() : -1;
    Serial.printf("[reg] 0x%02X=0x%02X\\n", r, v & 0xFF);
  }""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("use Wire")
