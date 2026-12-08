import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("""  int phase = 0;
  const int total = frames * 4;""",
"""  int phase = 0;
  const int step = max(1, (int)((hz * 128.0f) / 16000.0f + 0.5f));
  const int total = frames * 4;""")
s = s.replace("""  size_t wrote = 0;
  const int step = max(1, (int)((hz * 128.0f) / 16000.0f + 0.5f));
  wrote = i2s.write""", """  size_t wrote = 0;
  wrote = i2s.write""")
s = s.replace("  int16_t buf[256];\n", "")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("step moved up")
