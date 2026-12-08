import pathlib

ui = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp")
lines = ui.read_text(encoding="utf-8", errors="replace").split("\n")
changed = []

# 1) 中文小字/标题用自造点阵字体（16px 1bpp），数字英文靠 font 内部的 fallback 回退
for i, l in enumerate(lines):
    if l.startswith("const lv_font_t *F_SM = &lv_font_montserrat_14;"):
        lines[i] = "const lv_font_t *F_SM = &lv_font_cn16;"
        changed.append("F_SM")
    elif l.startswith("const lv_font_t *F_MD = &lv_font_montserrat_20;"):
        lines[i] = "const lv_font_t *F_MD = &lv_font_cn16;"
        changed.append("F_MD")

# 2) 声明外部字体
if not any("extern const lv_font_t lv_font_cn16;" in l for l in lines):
    j = next(i for i, l in enumerate(lines) if l.startswith("const lv_font_t *F_SM"))
    lines[j:j] = ["extern const lv_font_t lv_font_cn16;  // src/zh_font_cn16.c", ""]
    changed.append("extern")

# 3) 设置页/自检页/气泡默认隐藏（否则一上电就盖在表盘上）
for i, l in enumerate(lines):
    if "g_settings = " in l and "lv_obj_create" in l:
        changed.append("settings@%d" % (i + 1))
    if "g_selftest = " in l and "lv_obj_create" in l:
        changed.append("selftest@%d" % (i + 1))

ui.write_text("\n".join(lines), encoding="utf-8")
print("ui.cpp:", changed)
