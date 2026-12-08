import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
if "i2s.begin 返回" not in s:
    s = s.replace("  if (!i2s.begin(", "  const bool i2s_ok = i2s.begin(")
    s = s.replace("I2S_STD_SLOT_BOTH)) {", "I2S_STD_SLOT_BOTH);\n  Serial.printf(\"[audio] i2s.begin 返回 %d, mclk=%d\\n\", (int)i2s_ok, AUDIO_MCLK);\n  if (!i2s_ok) {", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("log i2s.begin result")
