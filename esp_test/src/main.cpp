#include <Arduino.h>
#include "Wire.h"
#include "ESP_I2S.h"
I2SClass i2s;
#include "esp_check.h"
#include "es8311.h"
#include "canon.h"

#define IIC_SDA 15
#define IIC_SCL 14
#define EXAMPLE_SAMPLE_RATE 16000
#define EXAMPLE_VOICE_VOLUME 85
#define EXAMPLE_MIC_GAIN (es8311_mic_gain_t)(3)
#define I2C_NUM 0
const char *TAG = "esp32s3_i2s_es8311";

esp_err_t es8311_codec_init(void) {
  es8311_handle_t es_handle = es8311_create(I2C_NUM, ES8311_ADDRRES_0);
  ESP_RETURN_ON_FALSE(es_handle, ESP_FAIL, TAG, "es8311 create failed");
  const es8311_clock_config_t es_clk = {
      .mclk_inverted = false,
      .sclk_inverted = false,
      .mclk_from_mclk_pin = true,
      .mclk_frequency = EXAMPLE_SAMPLE_RATE * 256,
      .sample_frequency = EXAMPLE_SAMPLE_RATE};
  ESP_ERROR_CHECK(es8311_init(es_handle, &es_clk, ES8311_RESOLUTION_16, ES8311_RESOLUTION_16));
  ESP_RETURN_ON_ERROR(es8311_sample_frequency_config(es_handle, es_clk.mclk_frequency, es_clk.sample_frequency), TAG, "freq");
  ESP_RETURN_ON_ERROR(es8311_microphone_config(es_handle, false), TAG, "mic");
  ESP_RETURN_ON_ERROR(es8311_voice_volume_set(es_handle, EXAMPLE_VOICE_VOLUME, NULL), TAG, "vol");
  ESP_RETURN_ON_ERROR(es8311_microphone_gain_set(es_handle, EXAMPLE_MIC_GAIN), TAG, "gain");
  return ESP_OK;
}

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);
  i2s.setPins(41, 45, 40, 42, 16);
  if (!i2s.begin(I2S_MODE_STD, EXAMPLE_SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO, I2S_STD_SLOT_BOTH)) {
    Serial.println("Failed to initialize I2S bus!");
    return;
  }
  Wire.begin(IIC_SDA, IIC_SCL);
  pinMode(46, OUTPUT);
  digitalWrite(46, HIGH);
  es8311_codec_init();
  for (int r = 0; r < 0x50; r++) {
    Wire.beginTransmission(ES8311_ADDRRES_0);
    Wire.write((uint8_t)r);
    Wire.endTransmission(false);
    Wire.requestFrom((int)ES8311_ADDRRES_0, 1);
    int v = Wire.available() ? Wire.read() : -1;
    Serial.printf("[reg] 0x%02X=0x%02X\n", r, v & 0xFF);
  }
  Serial.printf("[test] canon %u bytes, 开始播放\n", (unsigned)canon_pcm_len);
  size_t w = i2s.write((uint8_t *)canon_pcm, canon_pcm_len);
  Serial.printf("[test] 写入 %u 字节\n", (unsigned)w);
}

void loop() {
  delay(3000);
  Serial.println("[test] 重复播放");
  i2s.write((uint8_t *)canon_pcm, canon_pcm_len);
}
