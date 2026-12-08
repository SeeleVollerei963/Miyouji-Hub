import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
if "esdump" not in s:
    s = s.replace('} else if (!strcmp(cmd, "esr")) {',
'''} else if (!strcmp(cmd, "esdump")) {
      for (int r = 0; r < 0x50; r++) {
        uint8_t v = 0;
        if (hw::es_reg_read(r, &v)) Serial.printf("[reg] 0x%02X=0x%02X\\n", r, v);
      }
    } else if (!strcmp(cmd, "esr")) {''')
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("esdump added")
