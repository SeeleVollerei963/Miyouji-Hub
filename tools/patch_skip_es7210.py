import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
if "AUDIO_DISABLE_ES7210" not in s:
    s = s.replace("  es7210_init();  // 双麦 ADC 也要初始化，否则 I2S DIN 上全是 0",
                  "  if (!g_disable_es7210) es7210_init();  // 双麦 ADC；诊断用开关，避免它抢 I2S 时钟")
    s = s.replace("es8311_handle_t es = nullptr;",
                  "es8311_handle_t es = nullptr;\nbool g_disable_es7210 = true;  // 诊断：先不初始化 ES7210，验证是否是它搅乱 I2S 时钟")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("es7210 optional")
