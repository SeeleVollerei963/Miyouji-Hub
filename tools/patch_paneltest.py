import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")


def find(anchor, start=0):
    for i in range(start, len(lines)):
        if anchor in lines[i]:
            return i
    raise SystemExit("no anchor: " + anchor)


if any("panel_pattern_test" in l for l in lines):
    print("already patched")
    raise SystemExit(0)

FUNC = r'''// 面板自检图案：8 条不同颜色的横带 + 每 50 行一条白色网格 + 左侧刻度，
// 用来判断"面板是不是把同一条带重复画了"
static void panel_pattern_test(bool direct_to_panel) {
  static const uint16_t BAND[8] = {0xF800, 0xFD20, 0xFFE0, 0x07E0,
                                   0x07FF, 0x001F, 0xF81F, 0xFFFF};
  const int bh = LCD_HEIGHT / 8;
  if (direct_to_panel) {
    for (int i = 0; i < 8; i++) {
      g_gfx->fillRect(0, i * bh, LCD_WIDTH, bh, BAND[i]);
    }
    for (int y = 0; y < LCD_HEIGHT; y += 50) {
      g_gfx->drawFastHLine(0, y, LCD_WIDTH, 0x0000);
    }
    for (int x = 0; x < LCD_WIDTH; x += 50) {
      g_gfx->drawFastVLine(x, 0, LCD_HEIGHT, 0x0000);
    }
    Serial.println("[test] 直接写面板完成");
    return;
  }
  for (int y = 0; y < LCD_HEIGHT; y++) {
    const uint16_t v = BAND[(y * 8) / LCD_HEIGHT];
    for (int x = 0; x < LCD_WIDTH; x++) {
      g_fb[(size_t)y * LCD_WIDTH + x] = v;
    }
  }
  for (int y = 0; y < LCD_HEIGHT; y += 50) {
    for (int x = 0; x < LCD_WIDTH; x++) g_fb[(size_t)y * LCD_WIDTH + x] = 0x0000;
  }
  for (int x = 0; x < LCD_WIDTH; x += 50) {
    for (int y = 0; y < LCD_HEIGHT; y++) g_fb[(size_t)y * LCD_WIDTH + x] = 0x0000;
  }
  g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);
  Serial.println("[test] 缓冲整帧 blit 完成");
}
'''
i = find("static void serial_cmd(char *line) {")
lines[i:i] = FUNC.split("\n") + [""]

j = find('  } else if (!strcmp(cmd, "c")) {')
lines[j:j] = [
    '  } else if (!strcmp(cmd, "T")) {',
    "    panel_pattern_test(false);",
    '  } else if (!strcmp(cmd, "U")) {',
    "    panel_pattern_test(true);",
]

p.write_text("\n".join(lines), encoding="utf-8")
print("patched, lines:", len(lines))
