import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("  i2s.write((uint8_t *)buf, n * 4);",
              "  size_t w = i2s.write((uint8_t *)buf, n * 4);\n    if (w != (size_t)(n * 4)) Serial.printf(\"[audio] 写失败 %u/%d\\n\", (unsigned)w, n * 4);\n    wrote += w;")
s = s.replace("  int phase = 0;\n  const int step = max(1, (int)((hz * 128.0f) / 16000.0f + 0.5f));",
              "  int phase = 0;\n  size_t wrote = 0;\n  const int step = max(1, (int)((hz * 128.0f) / 16000.0f + 0.5f));")
s = s.replace("  audio_pa(false);\n  return true;\n  }\n  \n  bool play_wav(",
              "  delay(60);  // 等 DMA 播完再关功放\n  audio_pa(false);\n  Serial.printf(\"[audio] tone 写入 %u 字节\\n\", (unsigned)wrote);\n  return true;\n  }\n  \n  bool play_wav(")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tone write logging")
