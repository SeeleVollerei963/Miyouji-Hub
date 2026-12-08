import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")


def find(anchor, start=0):
    for i in range(start, len(lines)):
        if anchor in lines[i]:
            return i
    raise SystemExit("找不到锚点: " + anchor)


# ---------- 1) flush_cb：重新走"合成到 g_fb"的路 ----------
i1 = find("static void lv_flush_cb")
i2 = find("static void rounder_cb")
NEW_FLUSH = """static void lv_flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *px_map) {
  const int w = area->x2 - area->x1 + 1;
  const int h = area->y2 - area->y1 + 1;
  if (g_fb && w > 0 && h > 0) {
    const uint16_t *src = (const uint16_t *)px_map;
    for (int y = 0; y < h; y++) {
      const int dy = area->y1 + y;
      if (dy < 0 || dy >= LCD_HEIGHT) continue;
      int dx = area->x1;
      int sw = w;
      const uint16_t *row = src + (size_t)y * (size_t)w;
      if (dx < 0) {
        row += -dx;
        sw += dx;
        dx = 0;
      }
      if (dx + sw > LCD_WIDTH) sw = LCD_WIDTH - dx;
      if (sw <= 0) continue;
      memcpy(&g_fb[(size_t)dy * LCD_WIDTH + dx], row, (size_t)sw * 2);
    }
  }
  lv_display_flush_ready(disp);
}
""".split("\n")
lines[i1:i2] = NEW_FLUSH

# ---------- 2) touch_read_cb 前半段：限速 + 硬复位 ----------
i3 = find("static void touch_read_cb")
i4 = find("const bool down = fnum8 > 0;")
NEW_TP = """static void touch_read_cb(lv_indev_t *indev, lv_indev_data_t *data) {
  static int16_t last_x = 0, last_y = 0;
  static bool pressed_last = false;
  static int16_t start_x = 0, start_y = 0;
  static uint32_t press_ms = 0;
  static uint32_t last_poll = 0;
  static uint16_t fails = 0;
  static uint32_t last_recover = 0;

  const uint32_t now_ms = millis();
  // 限速到 50Hz：读太勤会把 FT3168 读进 NACK 死循环
  if (now_ms - last_poll < 20) {
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  last_poll = now_ms;

  const bool intf = g_touch->IIC_Interrupt_Flag;
  if (intf) g_touch->IIC_Interrupt_Flag = false;

  uint8_t fnum8 = 0;
  int16_t raw_x = 0, raw_y = 0;
  if (!ft_read(fnum8, raw_x, raw_y)) {
    // 整串 NACK：先维持按下状态，连续失败才做硬复位（拉 TP_RST + 重挂总线）
    if (++fails > 12 && (now_ms - last_recover) > 3000) {
      fails = 0;
      last_recover = now_ms;
      pressed_last = false;
      Serial.println("[tp] 连续读失败，硬复位触摸芯片");
      pinMode(TP_RESET, OUTPUT);
      digitalWrite(TP_RESET, LOW);
      delay(10);
      digitalWrite(TP_RESET, HIGH);
      delay(60);
      i2c_bus_recover();
      g_touch->begin();
      g_touch->IIC_Write_Device_State(
          g_touch->Arduino_IIC_Touch::Device::TOUCH_POWER_MODE,
          g_touch->Arduino_IIC_Touch::Device_Mode::TOUCH_POWER_ACTIVE);
    }
    data->point.x = last_x;
    data->point.y = last_y;
    data->state = pressed_last ? LV_INDEV_STATE_PR : LV_INDEV_STATE_REL;
    return;
  }
  fails = 0;
""".split("\n")
lines[i3:i4] = NEW_TP

# ---------- 3) setup：分配后清零并发一次整帧，保证面板从干净状态开始 ----------
i5 = find("lv_init();")
INSERT = """  memset(g_fb, 0, (size_t)LCD_WIDTH * LCD_HEIGHT * 2);
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
""".split("\n")
lines[i5:i5] = INSERT

# ---------- 4) loop：恢复 30fps 整帧 blit ----------
i6 = find("poll_serial();")
BLIT = """  // 整帧 blit：LVGL 只把脏区合成进 g_fb，这里一次性推给面板（这条路已验证可靠）
  const uint32_t blit_gap = g_hw.screen_on ? 33 : 1000;
  if (now - last_blit >= blit_gap) {
    last_blit = now;
    if (g_fb) g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  }

  poll_serial();""".split("\n")
lines[i6:i6 + 1] = BLIT

p.write_text("\n".join(lines), encoding="utf-8")
print("ok lines:", len(lines))
