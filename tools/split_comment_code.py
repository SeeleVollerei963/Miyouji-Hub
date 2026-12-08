import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
lines = p.read_text(encoding="utf-8", errors="replace").split("\n")

# (唯一代码锚点, 该行应恢复的注释文字)
PAIRS = [
    ("g_gfx->drawRect(0, 0, LCD_WIDTH", "  // 1px 白边框"),
    ("g_gfx->drawFastHLine", "  // 十字线（中心 205,251）"),
    ("g_gfx->draw16bitRGBBitmap(area->x1", "    // 直接把 LVGL 画好的这块区域写进面板，不经过 PSRAM 整帧缓冲。"),
    ("static uint8_t g_bright_pct", "// 所以不做 gamma 校正，留一个百分比更好调。"),
    ("ui::selftest_set(1,", "  ui::selftest_set(0, true);           // 屏幕：能画到这里就算过"),
    ("if (!g_gfx->begin())", "  // 2) 屏"),
    ("const size_t draw_bytes", "  // 绘制缓冲放内部 RAM（410×40 两块），LVGL 只画脏区，flush 时直接写面板。"),
]

for anchor, newcomment in PAIRS:
    hit = None
    for i, ln in enumerate(lines):
        if anchor in ln and ln.find(anchor) > 0 and "//" in ln[: ln.find(anchor)]:
            hit = i
            break
    if hit is None:
        print("MISS", anchor)
        continue
    pos = lines[hit].find(anchor)
    code = lines[hit][pos:]
    lines[hit : hit + 1] = [newcomment, code]
    print("split", hit + 1, "->", anchor)

# 第 32 行那种"两段注释挤一行"的情况：注释里出现第二个 //
for i, ln in enumerate(lines):
    if ln.lstrip().startswith("//") and ln.count("//") >= 2:
        first = ln.find("//")
        second = ln.find("//", first + 2)
        if second > 0:
            a, b = ln[:second].rstrip(), ln[second:]
            lines[i : i + 1] = [
                "// 触摸标定：芯片原生坐标的四角实测值，线性映射到 410×502。",
                "// 实测 TL raw≈(35,59)、BR raw≈(371,470)、中心 raw≈(207,259)。",
            ]
            print("split comment line", i + 1)
            break

p.write_text("\n".join(lines), encoding="utf-8")
print("lines:", len(lines))
