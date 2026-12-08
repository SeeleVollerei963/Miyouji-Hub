import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(p, encoding="utf-8", errors="replace").read()

if "extern const lv_font_t lv_font_cn16;" not in s:
    s = s.replace('#include "ui.h"', '#include "ui.h"\n\nextern const lv_font_t lv_font_cn16;', 1)

s = s.replace(
    "const lv_font_fmt_txt_cmap_t *c = &f->dsc->cmaps[0];",
    "const lv_font_fmt_txt_dsc_t *fd = (const lv_font_fmt_txt_dsc_t *)f->dsc;\n"
    "    const lv_font_fmt_txt_cmap_t *c = &fd->cmaps[0];",
)
s = s.replace("(int)f->dsc->cmap_num", "(int)fd->cmap_num")

io.open(p, "w", encoding="utf-8").write(s)
print("patched extern + cast")
