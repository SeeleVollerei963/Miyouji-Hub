import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
# 1) 去掉 voice_mute 调用（厂商例程没有）
s = s.replace("  es8311_voice_mute(es, false);\n", "")
# 2) 音量 100 -> 85，与厂商一致
s = s.replace("es8311_voice_volume_set(es, 100, nullptr)", "es8311_voice_volume_set(es, 85, nullptr)")
# 3) play_tone 改成"先在 PSRAM 拼好整块，再一次 write"，复现厂商写模式
old_body = """  int phase = 0;
  size_t wrote = 0;"""
new_body = """  int phase = 0;
  const int total = frames * 4;
  int16_t *big = (int16_t *)heap_caps_malloc(total, MALLOC_CAP_SPIRAM);
  if (!big) return false;
  for (int i = 0; i < frames; i++) {
    big[i * 2] = SINE[phase];
    big[i * 2 + 1] = big[i * 2];
    phase = (phase + step) & 127;
  }
  size_t wrote = 0;"""
s = s.replace(old_body, new_body, 1)
old_loop = """  for (int i = 0; i < frames; i += 128) {
    const int n = min(128, frames - i);
    for (int k = 0; k < n; k++) {
      int16_t v = (int16_t)(SINE[phase] / 3);  // -30dB 左右，别太吵
      phase = (phase + step) & 127;
      buf[k * 2] = v;
      buf[k * 2 + 1] = v;
    }
    size_t w = i2s.write((uint8_t *)buf, n * 4);
    if (w != (size_t)(n * 4)) Serial.printf("[audio] 写失败 %u/%d\\n", (unsigned)w, n * 4);
    wrote += w;
  }"""
new_loop = """  wrote = i2s.write((uint8_t *)big, total);
  Serial.printf("[audio] tone %d Hz 写 %u/%d 字节\\n", hz, (unsigned)wrote, total);
  heap_caps_free(big);"""
s = s.replace(old_loop, new_loop, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("single big write, vol 85, no voice_mute")
