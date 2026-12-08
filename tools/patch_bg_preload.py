# -*- coding: utf-8 -*-
"""把 SD 帧在读完后一次性读进 PSRAM，运行时不再碰 SD —— 规避 sdmmc 读失败
   (diskio_sdmmc: sdmmc_read_blocks failed (0x101)) 与播放卡顿。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\bgplay.cpp"
s = io.open(P, encoding="utf-8").read()

# 1) 帧缓存表
s = s.replace(
    "int g_frames = 0;\nint g_src = SRC_NONE;",
    """struct Frame {
  uint8_t *p;
  uint32_t n;
};
Frame g_buf[MAX_FRAMES];      // SD 帧读进 PSRAM 后的常驻副本
size_t g_buf_bytes = 0;
constexpr size_t BUF_MAX = 4 * 1024 * 1024;

int g_frames = 0;
int g_src = SRC_NONE;""",
)

# 2) load_sd 改成从 PSRAM 副本解码
old_load = s[s.index("bool load_sd(int idx) {"):s.index("bool load_frame(int idx) {")]
new_load = """bool load_sd(int idx) {
  if (idx < 0 || idx >= g_frames || !g_buf[idx].p) return false;
  if (!g_jpeg.openRAM(g_buf[idx].p, (int)g_buf[idx].n, draw_cb)) return false;
  g_jpeg.setPixelType(RGB565_LITTLE_ENDIAN);
  bool ok = g_jpeg.decode(0, 0, 0) != 0;
  g_jpeg.close();
  return ok;
}

// 开播前把 SD 上的帧全部读进 PSRAM；返回成功读入的帧数
int preload_sd() {
  int n = 0;
  for (int i = 1; i <= MAX_FRAMES; i++) {
    char path[40];
    snprintf(path, sizeof(path), "/bg/f_%06d.jpg", i);
    if (!SD_MMC.exists(path)) break;
    File f = SD_MMC.open(path, FILE_READ);
    if (!f) break;
    uint32_t sz = (uint32_t)f.size();
    if (sz == 0 || sz > 200 * 1024 || g_buf_bytes + sz > BUF_MAX) {
      f.close();
      break;
    }
    uint8_t *p = (uint8_t *)heap_caps_malloc(sz, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (!p) {
      f.close();
      break;
    }
    size_t got = f.read(p, sz);
    f.close();
    if (got != sz || p[0] != 0xFF || p[1] != 0xD8) {
      free(p);
      break;
    }
    g_buf[n].p = p;
    g_buf[n].n = sz;
    g_buf_bytes += sz;
    n++;
  }
  Serial.printf("[bg] 预载 %d 帧到 PSRAM，共 %uKB\\n", n, (unsigned)(g_buf_bytes / 1024));
  return n;
}

"""
s = s.replace(old_load, new_load, 1)

# 3) begin()：SD 分支改用 preload
s = s.replace(
    """    if (n > 0) {
      g_frames = n;
      g_src = SRC_SD;
    }""",
    """    if (n > 0) {
      int loaded = preload_sd();
      if (loaded > 0) {
        g_frames = loaded;
        g_src = SRC_SD;
      }
    }""",
)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
