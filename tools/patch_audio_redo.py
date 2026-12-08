import io
P = r"watch/src/hw.cpp"
s = io.open(P, encoding="utf-8").read()
if "audio_redo" not in s:
    s = s.replace("bool play_wav(const uint8_t *data, size_t len) {",
'''void audio_redo() {
  Serial.println("[audio] redo: 重新 begin I2S 并重建 ES8311");
  i2s.end();
  delay(50);
  i2s.setPins(AUDIO_BCLK, AUDIO_LRCK, AUDIO_DOUT, AUDIO_DIN, AUDIO_MCLK);
  bool ok = i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO,
                      I2S_STD_SLOT_BOTH);
  Serial.printf("[audio] redo i2s=%d\\n", (int)ok);
  if (es) es8311_destroy(es);
  es = es8311_create(0, ES8311_ADDRRES_0);
  es8311_clock_config_t clk = {};
  clk.mclk_inverted = false;
  clk.sclk_inverted = false;
  clk.mclk_from_mclk_pin = true;
  clk.mclk_frequency = 16000 * 256;
  clk.sample_frequency = 16000;
  esp_err_t e1 = es8311_init(es, &clk, ES8311_RESOLUTION_16, ES8311_RESOLUTION_16);
  esp_err_t e2 = es8311_sample_frequency_config(es, clk.mclk_frequency, clk.sample_frequency);
  esp_err_t e3 = es8311_microphone_config(es, false);
  esp_err_t e4 = es8311_voice_volume_set(es, 85, nullptr);
  Serial.printf("[audio] redo init: %d %d %d %d\\n", (int)e1, (int)e2, (int)e3, (int)e4);
  audio_inited = (e1 == ESP_OK && e2 == ESP_OK);
}

bool play_wav(const uint8_t *data, size_t len) {''')
io.open(P, "w", encoding="utf-8", newline="\n").write(s)

P2 = r"watch/src/hw.h"
h = io.open(P2, encoding="utf-8").read()
if "audio_redo" not in h:
    h = h.replace("bool play_wav(const uint8_t *data, size_t len);",
                  "bool play_wav(const uint8_t *data, size_t len);\nvoid audio_redo();")
io.open(P2, "w", encoding="utf-8", newline="\n").write(h)

P3 = r"watch/src/main.cpp"
m = io.open(P3, encoding="utf-8").read()
if "audio_redo" not in m:
    m = m.replace('} else if (!strcmp(cmd, "beep")) {',
'''} else if (!strcmp(cmd, "airedo")) {
      hw::audio_redo();
      hw::play_tone(1000, 900);
    } else if (!strcmp(cmd, "beep")) {''')
io.open(P3, "w", encoding="utf-8", newline="\n").write(m)
print("airedo added")
