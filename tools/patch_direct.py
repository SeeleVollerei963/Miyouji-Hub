import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")


def find(anchor, start=0):
    for i in range(start, len(lines)):
        if anchor in lines[i]:
            return i
    raise SystemExit("no anchor: " + anchor)


# ---------- 1) flush：DIRECT 模式下只有一块整屏缓冲，flush 只需 ready ----------
i1 = find("static void lv_flush_cb")
i2 = find("static void rounder_cb")
NEW_FLUSH = """static void lv_flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *px_map) {
  // DIRECT 渲染：LVGL 直接画进整屏 PSRAM 缓冲，面板由 loop 里整帧推一次。
  // （CO5300 的局部窗口写入不可靠，必须整帧 blit。）
  LV_UNUSED(area);
  LV_UNUSED(px_map);
  lv_display_flush_ready(disp);
}
""".split("\n")
lines[i1:i2] = NEW_FLUSH

# ---------- 2) setup：删掉两块 40 行小缓冲，改用整屏 PSRAM 缓冲 + DIRECT ----------
i3 = find("// 绘制缓冲放内部 RAM")
i4 = find("lv_display_set_flush_cb(disp, lv_flush_cb);")
NEW_SETUP = """  // DIRECT 渲染：整屏缓冲就是 g_fb（PSRAM），LVGL 直接画进去，loop 整帧 blit
  lv_display_t *disp = lv_display_create(LCD_WIDTH, LCD_HEIGHT);
  lv_display_set_color_format(disp, LV_COLOR_FORMAT_RGB565);
  lv_display_set_buffers(disp, g_fb, NULL, (uint32_t)LCD_WIDTH * LCD_HEIGHT * 2,
                         LV_DISPLAY_RENDER_MODE_DIRECT);
  memset(g_fb, 0, (size_t)LCD_WIDTH * LCD_HEIGHT * 2);
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  lv_obj_invalidate(lv_screen_active());
""".split("\n")
lines[i3:i4] = NEW_SETUP

# ---------- 3) loop：整帧 blit 恢复 ----------
i5 = find("  poll_serial();")
BLIT = """  // 整帧 blit：只在整帧画完之后推一次，避免面板窗口错位
  const uint32_t blit_gap = g_hw.screen_on ? 33 : 1000;
  if (now - last_blit >= blit_gap) {
    last_blit = now;
    g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  }

  poll_serial();""".split("\n")
lines[i5:i5 + 1] = BLIT

p.write_text("\n".join(lines), encoding="utf-8")
print("patched, lines:", len(lines))
