# -*- coding: utf-8 -*-
"""动态背景接线：ui::set_bg_frame() + main.cpp 里初始化/播放/串口 v 命令。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UH = ROOT + r"\watch\src\ui.h"
UC = ROOT + r"\watch\src\ui.cpp"
MC = ROOT + r"\watch\src\main.cpp"
INI = ROOT + r"\watch\platformio.ini"

# ---------- ui.h ----------
h = io.open(UH, encoding="utf-8").read()
if "set_bg_frame" not in h:
    h = h.replace("void set_aod(bool on);",
                  "void set_aod(bool on);\n\n// 动态背景：把 410x502 RGB565 缓冲区换成当前背景图（数据必须在 PSRAM 常驻）\nvoid set_bg_frame(uint16_t *rgb565);")
    io.open(UH, "w", encoding="utf-8", newline="\n").write(h)
    print("ui.h ok")

# ---------- ui.cpp ----------
c = io.open(UC, encoding="utf-8").read()
if "void set_bg_frame(" not in c:
    anchor = "void set_aod(bool on) {"
    impl = """void set_bg_frame(uint16_t *rgb565) {
  if (!g_bg_img || !rgb565) return;
  static lv_image_dsc_t dsc;
  static bool inited = false;
  if (!inited) {
    memset(&dsc, 0, sizeof(dsc));
    dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
    dsc.header.cf = LV_COLOR_FORMAT_RGB565;
    dsc.header.w = W;
    dsc.header.h = H;
    inited = true;
  }
  dsc.header.stride = W * 2;
  dsc.data = (const uint8_t *)rgb565;
  dsc.data_size = (uint32_t)W * H * 2;
  lv_image_set_src(g_bg_img, &dsc);
  lv_obj_invalidate(g_bg_img);
}

"""
    assert anchor in c
    c = c.replace(anchor, impl + anchor, 1)
    io.open(UC, "w", encoding="utf-8", newline="\n").write(c)
    print("ui.cpp ok")

# ---------- main.cpp ----------
m = io.open(MC, encoding="utf-8").read()
if '#include "bgplay.h"' not in m:
    m = m.replace('#include "ui.h"', '#include "ui.h"\n#include "bgplay.h"', 1)

# setup 里：UI 初始化之后启动背景
if "bgplay::begin()" not in m:
    anchor = "  net::init();"
    assert anchor in m
    m = m.replace(anchor,
                  """  if (bgplay::begin()) {
    bgplay::start_fps(8);
    Serial.printf("[bg] 动态背景启动 8fps，共 %d 帧\\n", bgplay::frame_count());
  }
  net::init();""", 1)

# AOD 时不播（省电 + 防烧屏），醒屏继续
if "bgplay::stop();" not in m:
    m = m.replace("""    if (on) {
      ui::set_aod(true);""",
                  """    if (on) {
      ui::set_aod(true);
      bgplay::stop();""", 1) if """    if (on) {
      ui::set_aod(true);""" in m else m

# 串口：v <fps> 控制播放速度
if '"v"' not in m and "case 'v'" not in m:
    old_help = 'Serial.println("  w              亮度扫描 0%→100%");'
    if old_help in m:
        m = m.replace(old_help,
                      'Serial.println("  w              亮度扫描 0%→100%");\n'
                      '  Serial.println("  v <fps>        背景帧率（0=停，默认 8）");', 1)
    # 在 k 命令附近加 v 分支
    anchor_k = '  if (cmd && cmd[0] == \'k\') {'
    if anchor_k in m:
        m = m.replace(anchor_k,
                      '''  if (cmd && cmd[0] == 'v') {
    int fps = arg ? atoi(arg) : 8;
    bgplay::start_fps(fps);
    Serial.printf("[bg] fps=%d frames=%d 解码 %ums\\n", fps, bgplay::frame_count(),
                  (unsigned)bgplay::frame_ms());
    return;
  }
''' + anchor_k, 1)
io.open(MC, "w", encoding="utf-8", newline="\n").write(m)
print("main.cpp ok")

# ---------- platformio.ini ----------
ini = io.open(INI, encoding="utf-8").read()
if "JPEGDEC" not in ini:
    ini = ini.replace("bblanchon/ArduinoJson@^7.0.0", "bblanchon/ArduinoJson@^7.0.0\n\tbitbank2/JPEGDEC@^1.2.1")
    io.open(INI, "w", encoding="utf-8", newline="\n").write(ini)
    print("platformio.ini ok")
