import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")


def find(anchor, start=0):
    for i in range(start, len(lines)):
        if anchor in lines[i]:
            return i
    raise SystemExit("no anchor: " + anchor)


# ---------- 1) flush 回退到"分区直写面板"（这条路用户实测正常） ----------
i1 = find("static void lv_flush_cb")
i2 = find("static void rounder_cb")
NEW_FLUSH = """static void lv_flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *px_map) {
  const int w = area->x2 - area->x1 + 1;
  const int h = area->y2 - area->y1 + 1;
  if (w > 0 && h > 0) {
    g_gfx->draw16bitRGBBitmap(area->x1, area->y1, (uint16_t *)px_map, w, h);
  }
  lv_display_flush_ready(disp);
}
""".split("\n")
lines[i1:i2] = NEW_FLUSH

# ---------- 2) 删掉 loop 里的整帧 blit ----------
i3 = find("// 整帧 blit")
del lines[i3:i3 + 6]

# ---------- 3) 删掉上电时的 memset + 整帧 blit ----------
i4 = find("memset(g_fb, 0")
del lines[i4:i4 + 2]

# ---------- 4) 手势改用整段位移的最大值 ----------
i5 = find("static uint32_t press_seen = 0;")
lines[i5 + 1:i5 + 1] = ["  static int16_t max_dx = 0, max_dy = 0;"]

i6 = find("      press_ms = millis();")
lines[i6 + 1:i6 + 1] = ["      max_dx = 0;", "      max_dy = 0;"]

i7 = find("    last_x = x;")
lines[i7:i7] = [
    "    if (abs(x - start_x) > abs(max_dx)) max_dx = x - start_x;",
    "    if (abs(y - start_y) > abs(max_dy)) max_dy = y - start_y;",
]

i8 = find("      int dx = last_x - start_x;")
lines[i8] = "      int dx = max_dx;"
lines[i8 + 1] = "      int dy = max_dy;"

# ---------- 5) 手势判定加日志 ----------
i9 = find("      cal_collect(last_x, last_y);")
lines[i9 + 1:i9 + 1] = [
    "      Serial.printf(\"[swipe] dx=%d dy=%d held=%lums\\n\", dx, dy, (unsigned long)held);",
]

p.write_text("\n".join(lines), encoding="utf-8")
print("patched, lines:", len(lines))
