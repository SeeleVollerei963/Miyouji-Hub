# -*- coding: utf-8 -*-
"""小人按内容包围盒放大（去掉 48x60 画布左右各 7px 空白），人像盘再缩一点。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old_loop = '''  for (int y = 0; y < h; y++) {
    int sy = y / v.scale;
    uint16_t *row = v.buf + (size_t)y * w;
    for (int x = 0; x < w; x++) {
      int sx = x / v.scale;
      int idx = sy * CHIBI_W + sx;'''
new_loop = '''  // 48x60 画布里真正有像素的区域是 x=8..41 / y=0..57，按它铺满目标框，人物才显得大
  for (int y = 0; y < h; y++) {
    int sy = CHIBI_CY0 + (y * (CHIBI_CY1 - CHIBI_CY0)) / h;
    uint16_t *row = v.buf + (size_t)y * w;
    for (int x = 0; x < w; x++) {
      int sx = CHIBI_CX0 + (x * (CHIBI_CX1 - CHIBI_CX0)) / w;
      int idx = sy * CHIBI_W + sx;'''
assert old_loop in s
s = s.replace(old_loop, new_loop)

if "CHIBI_CX0" not in s.split("void chibi_decode")[0]:
    s = s.replace("// ---------- 页面构建 ----------",
                  "#define CHIBI_CX0 8\n"
                  "#define CHIBI_CX1 42\n"
                  "#define CHIBI_CY0 0\n"
                  "#define CHIBI_CY1 58\n\n"
                  "// ---------- 页面构建 ----------")

pairs = [
    ("g_face_frame = box(p, 186, 128, 206, 256, C_CARD, LV_OPA_COVER, 103, accent());",
     "g_face_frame = box(p, 190, 134, 196, 244, C_CARD, LV_OPA_COVER, 98, accent());"),
    ("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 186, 388);",
     "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 190, 382);"),
    ("lv_obj_set_width(g_lbl_skin_name, 206);", "lv_obj_set_width(g_lbl_skin_name, 196);"),
]
for a, b in pairs:
    assert a in s, a[:40]
    s = s.replace(a, b)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
