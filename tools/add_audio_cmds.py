import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
anchor = '} else if (!strcmp(cmd, "P")) {'
assert anchor in s
add = '''} else if (!strcmp(cmd, "beep")) {
      const int hz = arg ? atoi(arg) : 1000;
      hw::audio_pa_force(true);
      hw::play_tone((uint16_t)(hz > 0 ? hz : 1000), 900);
      Serial.printf("[beep] %d Hz done\\n", hz);
    } else if (!strcmp(cmd, "pa")) {
      hw::audio_pa_force(arg && arg[0] == '0' ? false : true);
    } else if (!strcmp(cmd, "esw")) {
      char *cur = arg;
      char *a1 = next_tok(&cur);
      char *a2 = next_tok(&cur);
      if (a1 && a2) {
        const uint8_t reg = (uint8_t)strtoul(a1, nullptr, 0);
        const uint8_t val = (uint8_t)strtoul(a2, nullptr, 0);
        const bool ok = hw::es_reg_write(reg, val);
        Serial.printf("[es] W 0x%02X <- 0x%02X %s\\n", reg, val, ok ? "ok" : "fail");
      }
    } else if (!strcmp(cmd, "esr")) {
      const uint8_t reg = (uint8_t)(arg ? strtoul(arg, nullptr, 0) : 0);
      uint8_t v = 0;
      const bool ok = hw::es_reg_read(reg, &v);
      Serial.printf("[es] R 0x%02X = 0x%02X %s\\n", reg, v, ok ? "ok" : "fail");
    '''
s = s.replace(anchor, add + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("beep/pa/esw/esr commands added")
