import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace('''bool es_reg_write(uint8_t reg, uint8_t val) {
  if (!es) return false;
  return es8311_write_reg(es, reg, val) == ESP_OK;
}

bool es_reg_read(uint8_t reg, uint8_t *out) {
  if (!es) return false;
  return es8311_read_reg(es, reg, out) == ESP_OK;
}''',
'''bool es_reg_write(uint8_t reg, uint8_t val) {
  if (!es) return false;
  I2cGuard g;
  Wire.beginTransmission(ES8311_ADDRRES_0);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission() == 0;
}

bool es_reg_read(uint8_t reg, uint8_t *out) {
  if (!es || !out) return false;
  I2cGuard g;
  Wire.beginTransmission(ES8311_ADDRRES_0);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)ES8311_ADDRRES_0, (uint8_t)1) != 1) return false;
  *out = (uint8_t)Wire.read();
  return true;
}''')
s = s.replace("es8311_voice_volume_set(es, 100, nullptr);",
              "es8311_voice_volume_set(es, 100, nullptr);\n  es8311_voice_mute(es, false);")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("es reg via Wire + unmute")
