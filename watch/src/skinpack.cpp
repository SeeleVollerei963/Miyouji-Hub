// SD 皮肤包加载器：整个包读进 PSRAM，ui 直接指过去，运行期不再碰 SD。
#include "skinpack.h"

#include <Arduino.h>
#include <SD_MMC.h>
#include <esp_heap_caps.h>
#include <string.h>

namespace skinpack {
namespace {
constexpr const char *PATH = "/skins/skin_pack.bin";
constexpr uint32_t MAX_BYTES = 512 * 1024;
constexpr uint32_t HDR = 12;  // magic + 版本/数量 + cw/ch

uint8_t *g_data = nullptr;
uint32_t g_len = 0;
int g_skins = 0, g_exprs = 0, g_cw = 0, g_ch = 0;
uint32_t g_skin_stride = 0;  // name + pal + exprs*frame

inline uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }

uint32_t frame_bytes() { return (uint32_t)(g_cw * g_ch / 2); }
}  // namespace

bool ready() { return g_data != nullptr; }
int skin_count() { return ready() ? g_skins : 0; }
int expr_count() { return ready() ? g_exprs : 0; }
int width() { return g_cw; }
int height() { return g_ch; }

const uint16_t *pal(int skin) {
  if (!ready() || skin < 0 || skin >= g_skins) return nullptr;
  const uint8_t *p = g_data + HDR + (uint32_t)skin * g_skin_stride;
  // name[8] 之后是 16 个 u16
  return (const uint16_t *)(p + 8);
}

const uint8_t *frame(int skin, int expr) {
  if (!ready() || skin < 0 || skin >= g_skins || expr < 0 || expr >= g_exprs) return nullptr;
  const uint8_t *p = g_data + HDR + (uint32_t)skin * g_skin_stride;
  return p + 8 + 32 + (uint32_t)expr * frame_bytes();
}

bool load() {
  if (g_data) {
    free(g_data);
    g_data = nullptr;
  }
  g_skins = g_exprs = g_cw = g_ch = 0;

  File f = SD_MMC.open(PATH, FILE_READ);
  if (!f) {
    Serial.println("[skin] SD 上没有皮肤包，用固件内嵌皮肤");
    return false;
  }
  uint32_t n = (uint32_t)f.size();
  if (n < 12 || n > MAX_BYTES) {
    Serial.printf("[skin] 皮肤包大小异常 %u\n", (unsigned)n);
    f.close();
    return false;
  }
  uint8_t *p = (uint8_t *)heap_caps_malloc(n, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
  if (!p) {
    Serial.println("[skin] PSRAM 不足，皮肤包不加载");
    f.close();
    return false;
  }
  size_t got = f.read(p, n);
  f.close();
  if (got != n) {
    free(p);
    return false;
  }

  if (memcmp(p, "SKN1", 4) != 0) {
    Serial.println("[skin] 皮肤包 magic 不对");
    free(p);
    return false;
  }
  uint8_t ver = p[4];
  int skins = p[5];
  int exprs = p[6];
  int cw = rd16(p + 8);
  int ch = rd16(p + 10);
  if (ver != 1 || skins <= 0 || skins > 8 || exprs <= 0 || exprs > 8 || cw != 48 || ch != 60) {
    Serial.printf("[skin] 皮肤包参数不对 ver=%u skins=%d exprs=%d %dx%d\n", ver, skins, exprs, cw, ch);
    free(p);
    return false;
  }
  uint32_t stride = 8 + 32 + (uint32_t)exprs * (uint32_t)(cw * ch / 2);
  if (HDR + (uint32_t)skins * stride > n) {
    Serial.println("[skin] 皮肤包长度不够");
    free(p);
    return false;
  }

  g_data = p;
  g_len = n;
  g_skins = skins;
  g_exprs = exprs;
  g_cw = cw;
  g_ch = ch;
  g_skin_stride = stride;
  Serial.printf("[skin] SD 皮肤包已加载：%d 套 × %d 表情，%uKB\n", g_skins, g_exprs,
                (unsigned)(n / 1024));
  return true;
}

bool save(const uint8_t *data, uint32_t length) {
  if (!data || length < 12 || length > MAX_BYTES) return false;
  if (!SD_MMC.exists("/skins")) {
    if (!SD_MMC.mkdir("/skins")) {
      Serial.println("[skin] 建 /skins 目录失败");
      return false;
    }
  }
  File f = SD_MMC.open(PATH, FILE_WRITE);
  if (!f) return false;
  size_t w = f.write(data, length);
  f.close();
  if (w != length) {
    Serial.printf("[skin] 写入不完整 %u/%u\n", (unsigned)w, (unsigned)length);
    return false;
  }
  File v = SD_MMC.open(PATH, FILE_READ);
  uint32_t got = v ? (uint32_t)v.size() : 0;
  if (v) v.close();
  Serial.printf("[skin] 已写入 %s %u/%u 字节\n", PATH, (unsigned)got, (unsigned)length);
  return got == length;
}

}  // namespace skinpack
