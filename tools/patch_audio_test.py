# -*- coding: utf-8 -*-
"""加 r 命令：录 2 秒 → 加 WAV 头 → 从喇叭放回来（纯本机自测，不依赖桥）。"""
import io

M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(M, encoding="utf-8").read()

helper = '''
// 录音自测：16k/16bit/双声道录 2 秒，套一个 WAV 头，再从喇叭放回去
static void audio_selftest() {
  static uint8_t *buf = nullptr;
  const size_t hdr = 44;
  const size_t cap = 16000 * 2 * 2 * 2;  // 2 秒
  if (!buf) {
    buf = (uint8_t *)heap_caps_malloc(hdr + cap, MALLOC_CAP_SPIRAM);
    if (!buf) {
      Serial.println("[audio] PSRAM 分配失败");
      return;
    }
  }
  ui::toast("录音 2 秒…");
  Serial.println("[audio] 开始录音 2 秒");
  if (!hw::rec_start()) {
    Serial.println("[audio] rec_start 失败");
    return;
  }
  size_t got = 0;
  const uint32_t t0 = millis();
  while (millis() - t0 < 2000 && got < cap) {
    size_t n = hw::rec_read(buf + hdr + got, 4096);
    if (n == 0) break;
    got += n;
  }
  hw::rec_stop();
  Serial.printf("[audio] 录到 %u 字节（%.2f 秒）\\n", (unsigned)got, got / 64000.0f);

  // 峰值判活：静音时峰值应该很小
  int16_t peak = 0;
  const int16_t *pcm = (const int16_t *)(buf + hdr);
  for (size_t i = 0; i < got / 2; i++) {
    int16_t v = pcm[i] < 0 ? -pcm[i] : pcm[i];
    if (v > peak) peak = v;
  }
  Serial.printf("[audio] 峰值 %d/32767\\n", (int)peak);

  // WAV 头（PCM16 / 16k / 2ch）
  uint32_t rate = 16000, ch = 2, bits = 16;
  uint32_t data_len = got;
  uint32_t byte_rate = rate * ch * bits / 8;
  uint32_t block_align = ch * bits / 8;
  memcpy(buf + 0, "RIFF", 4);
  uint32_t riff = 36 + data_len;
  memcpy(buf + 4, &riff, 4);
  memcpy(buf + 8, "WAVEfmt ", 8);
  uint32_t fmtsz = 16;
  memcpy(buf + 16, &fmtsz, 4);
  uint16_t pcm_fmt = 1;
  memcpy(buf + 20, &pcm_fmt, 2);
  uint16_t ch16 = (uint16_t)ch;
  memcpy(buf + 22, &ch16, 2);
  memcpy(buf + 24, &rate, 4);
  memcpy(buf + 28, &byte_rate, 4);
  uint16_t ba = (uint16_t)block_align;
  memcpy(buf + 32, &ba, 2);
  uint16_t b16 = (uint16_t)bits;
  memcpy(buf + 34, &b16, 2);
  memcpy(buf + 36, "data", 4);
  memcpy(buf + 40, &data_len, 4);

  ui::toast("回放中…");
  bool ok = hw::play_wav(buf, hdr + data_len);
  Serial.printf("[audio] 回放%s\\n", ok ? "完成" : "失败");
  ui::toast(ok ? "回放完成" : "回放失败");
}

'''

if "static void audio_selftest" not in s:
    s = s.replace("static void serial_cmd(char *line) {", helper + "static void serial_cmd(char *line) {")

if '!strcmp(cmd, "r")' not in s:
    s = s.replace('  } else if (!strcmp(cmd, "t")) {',
                  '  } else if (!strcmp(cmd, "r")) {\n'
                  '    audio_selftest();\n'
                  '  } else if (!strcmp(cmd, "t")) {')
    s = s.replace('  Serial.println("  t           弹一个测试悬浮窗");',
                  '  Serial.println("  t           弹一个测试悬浮窗");\n'
                  '  Serial.println("  r           录音 2 秒并立即回放（音频自测）");')

io.open(M, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
