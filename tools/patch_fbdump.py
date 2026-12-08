import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")


def find(anchor, start=0):
    for i in range(start, len(lines)):
        if anchor in lines[i]:
            return i
    raise SystemExit("no anchor: " + anchor)


if any("dump_fb_ascii" in l for l in lines):
    print("already patched")
    raise SystemExit(0)

FUNC = r'''// 把 g_fb 降采样成 ASCII 打在串口上：确认缓冲里到底是"正常界面"还是"重复条带"
static void dump_fb_ascii() {
  static const char *RAMP = " .:-=+*#%@";
  if (!g_fb) {
    Serial.println("[fb] g_fb null");
    return;
  }
  const int cols = 64, rows = 40;
  uint32_t sum = 0;
  Serial.printf("[fb] %dx%d fb=%p\n", LCD_WIDTH, LCD_HEIGHT, (void *)g_fb);
  for (int r = 0; r < rows; r++) {
    char line[cols + 1];
    for (int c = 0; c < cols; c++) {
      const int x = c * LCD_WIDTH / cols;
      const int y = r * LCD_HEIGHT / rows;
      const uint16_t v = g_fb[(size_t)y * LCD_WIDTH + x];
      const int lum = ((v >> 11) & 0x1F) * 2 + ((v >> 5) & 0x3F) + (v & 0x1F) * 2;
      line[c] = RAMP[(lum * 9) / 124];
      sum += lum;
    }
    line[cols] = 0;
    Serial.println(line);
  }
  Serial.printf("[fb] lum sum=%u\n", (unsigned)sum);
}
'''
i = find("static void serial_cmd(char *line) {")
lines[i:i] = FUNC.split("\n") + [""]

j = find('  } else if (!strcmp(cmd, "c")) {')
lines[j:j] = [
    '  } else if (!strcmp(cmd, "g")) {',
    "    dump_fb_ascii();",
    '  } else if (!strcmp(cmd, "f")) {',
    "    if (g_fb) g_gfx->draw16bitRGBBitmap(0, 0, g_fb, LCD_WIDTH, LCD_HEIGHT);",
    '    Serial.println("[fb] blit once");',
]

p.write_text("\n".join(lines), encoding="utf-8")
print("patched, lines:", len(lines))
