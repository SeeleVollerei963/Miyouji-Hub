import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
old_start = s.find("void fetch_and_play_tts(const char *text) {")
old_end = s.find("void worker_task(void *) {")
assert old_start > 0 and old_end > old_start
new = '''void fetch_and_play_tts(const char *text) {
  if (!text || !*text) return;
  const String h = host();
  const String tk = token();

  // 中文必须百分号编码，否则 URL 非法 -> http.begin 直接失败（之前就卡在这）
  char enc[3 * 128];
  size_t o = 0;
  for (const uint8_t *p = (const uint8_t *)text; *p && o < sizeof(enc) - 4; p++) {
    const uint8_t c = *p;
    if ((c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || c == '-' ||
        c == '_' || c == '.' || c == '~') {
      enc[o++] = (char)c;
    } else {
      static const char *hex = "0123456789ABCDEF";
      enc[o++] = '%';
      enc[o++] = hex[c >> 4];
      enc[o++] = hex[c & 0x0F];
    }
  }
  enc[o] = 0;

  char url[512];
  snprintf(url, sizeof(url), "http://%s/tts?text=%s&token=%s", h.c_str(), enc, tk.c_str());
  Serial.printf("[tts] GET %s\\n", url);

  HTTPClient http;
  http.setTimeout(15000);
  http.setConnectTimeout(2000);
  if (!http.begin(url)) {
    Serial.println("[tts] begin 失败");
    return;
  }
  const int code = http.GET();
  if (code != 200) {
    Serial.printf("[tts] HTTP %d\\n", code);
    http.end();
    return;
  }
  const int len = http.getSize();
  if (len <= 44 || len > 2 * 1024 * 1024) {
    Serial.printf("[tts] bad size %d\\n", len);
    http.end();
    return;
  }
  uint8_t *buf = (uint8_t *)heap_caps_malloc(len, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!buf) {
    Serial.println("[tts] 没内存");
    http.end();
    return;
  }
  WiFiClient *st = http.getStreamPtr();
  const size_t got = st->readBytes(buf, len);
  http.end();
  Serial.printf("[tts] 收到 %u/%d 字节\\n", (unsigned)got, len);
  if (got == (size_t)len) {
    Serial.println("[tts] 开始播放");
    hw::play_wav(buf, len);
    Serial.println("[tts] 播放结束");
  }
  heap_caps_free(buf);
}

'''
s = s[:old_start] + new + s[old_end:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tts urlencode + logs")
