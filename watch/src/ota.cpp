// 两段式 OTA 实现：下载器只写 SD，用户确认后才 Update 写 flash。
#include "ota.h"

#include <Arduino.h>
#include <HTTPClient.h>
#include <SD_MMC.h>
#include <Update.h>
#include <WiFi.h>
#include <mbedtls/md5.h>

namespace ota {
namespace {
constexpr const char *DIR = "/ota";
constexpr const char *PATH = "/ota/fw.bin";
constexpr uint32_t MAX_BYTES = 8UL * 1024 * 1024;

uint32_t g_size = 0;
char g_md5[33] = {0};

void to_hex(const uint8_t *d, char *out) {
  static const char *hx = "0123456789abcdef";
  for (int i = 0; i < 16; i++) {
    out[i * 2] = hx[d[i] >> 4];
    out[i * 2 + 1] = hx[d[i] & 0x0F];
  }
  out[32] = 0;
}
}  // namespace

uint32_t image_size() { return g_size; }
const char *image_md5() { return g_md5; }
const char *image_path() { return PATH; }

bool download(const char *url, const char *md5_expect) {
  if (!url || !*url) return false;
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[ota] WiFi 未连接，不能下载");
    return false;
  }
  if (!SD_MMC.exists(DIR) && !SD_MMC.mkdir(DIR)) {
    Serial.println("[ota] 建 /ota 目录失败");
    return false;
  }

  HTTPClient http;
  http.setTimeout(15000);
  if (!http.begin(url)) {
    Serial.println("[ota] http.begin 失败");
    return false;
  }
  int code = http.GET();
  if (code != 200) {
    Serial.printf("[ota] GET 返回 %d\n", code);
    http.end();
    return false;
  }
  int len = http.getSize();
  if (len > 0 && (uint32_t)len > MAX_BYTES) {
    Serial.printf("[ota] 文件太大 %d\n", len);
    http.end();
    return false;
  }
  Serial.printf("[ota] 开始下载 %d 字节 → %s\n", len, PATH);

  File f = SD_MMC.open(PATH, FILE_WRITE);
  if (!f) {
    Serial.println("[ota] 打不开目标文件");
    http.end();
    return false;
  }

  mbedtls_md5_context ctx;
  mbedtls_md5_init(&ctx);
  mbedtls_md5_starts(&ctx);

  WiFiClient *stream = http.getStreamPtr();
  uint8_t buf[2048];
  uint32_t total = 0;
  uint32_t last_report = 0;
  while (http.connected() && (len < 0 || total < (uint32_t)len)) {
    size_t avail = stream->available();
    if (!avail) {
      if (!http.connected()) break;
      delay(2);
      continue;
    }
    int n = stream->readBytes(buf, avail > sizeof(buf) ? sizeof(buf) : avail);
    if (n <= 0) continue;
    f.write(buf, n);
    mbedtls_md5_update(&ctx, buf, n);
    total += n;
    if (total - last_report >= 128 * 1024) {
      last_report = total;
      Serial.printf("[ota] %uKB / %dKB\n", (unsigned)(total / 1024), len / 1024);
    }
  }
  http.end();
  f.close();

  uint8_t digest[16];
  mbedtls_md5_finish(&ctx, digest);
  mbedtls_md5_free(&ctx);
  to_hex(digest, g_md5);
  g_size = total;

  Serial.printf("[ota] 下载完成 %u 字节，md5=%s\n", (unsigned)total, g_md5);
  if (total < 256 * 1024) {
    Serial.println("[ota] 文件可疑地小，丢弃");
    SD_MMC.remove(PATH);
    return false;
  }
  if (md5_expect && *md5_expect && strcasecmp(md5_expect, g_md5) != 0) {
    Serial.printf("[ota] md5 不匹配（期望 %s），丢弃\n", md5_expect);
    SD_MMC.remove(PATH);
    g_size = 0;
    return false;
  }
  return true;
}

bool flash_and_reboot() {
  File f = SD_MMC.open(PATH, FILE_READ);
  if (!f) {
    Serial.println("[ota] 没有已下载的固件，先执行下载");
    return false;
  }
  uint32_t size = (uint32_t)f.size();
  if (size < 256 * 1024) {
    Serial.printf("[ota] 固件太小 %u，拒绝刷写\n", (unsigned)size);
    f.close();
    return false;
  }
  Serial.printf("[ota] 开始写 flash，%u 字节\n", (unsigned)size);
  if (!Update.begin(size, U_FLASH)) {
    Serial.printf("[ota] Update.begin 失败: %s\n", Update.errorString());
    f.close();
    return false;
  }
  uint8_t buf[4096];
  uint32_t done = 0;
  while (done < size) {
    size_t n = f.read(buf, sizeof(buf));
    if (!n) break;
    if (Update.write(buf, n) != n) {
      Serial.printf("[ota] 写入失败 @%u: %s\n", (unsigned)done, Update.errorString());
      Update.abort();
      f.close();
      return false;
    }
    done += n;
    if (done % (256 * 1024) < sizeof(buf)) {
      Serial.printf("[ota] 写入 %u%%\n", (unsigned)(done * 100 / size));
    }
  }
  f.close();
  if (!Update.end(true)) {
    Serial.printf("[ota] Update.end 失败: %s\n", Update.errorString());
    return false;
  }
  SD_MMC.remove(PATH);  // 升级包用完即删，避免下次开机还提示
  Serial.printf("[ota] 刷写完成 %u 字节，2 秒后重启\n", (unsigned)done);
  delay(2000);
  ESP.restart();
  return true;
}

}  // namespace ota
