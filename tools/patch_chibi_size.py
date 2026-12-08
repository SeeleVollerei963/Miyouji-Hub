# -*- coding: utf-8 -*-
"""小人支持任意目标尺寸：ChibiView 里存 w/h，表盘用 216x270，皮肤卡 96x120。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

s = s.replace('''  int scale = 1;
  int skin = -1;''', '''  int scale = 1;
  int w = CHIBI_W;   // 显示宽（像素），可以不等于 CHIBI_W*scale
  int h = CHIBI_H;   // 显示高
  int skin = -1;''')

old_alloc = s[s.find("void chibi_alloc(ChibiView &v, int scale) {"):]
old_alloc = old_alloc[:old_alloc.find("\n}\n") + 3]
new_alloc = '''void chibi_alloc(ChibiView &v, int w, int h) {
  v.w = w;
  v.h = h;
  v.buf = (uint16_t *)heap_caps_malloc((size_t)w * h * 2, MALLOC_CAP_SPIRAM);
  if (!v.buf) {
    Serial.println("[ui] 小人缓冲分配失败");
    return;
  }
  memset(&v.dsc, 0, sizeof(v.dsc));
  v.dsc.header.magic = LV_IMAGE_HEADER_MAGIC;
  v.dsc.header.cf = LV_COLOR_FORMAT_RGB565;
  v.dsc.header.w = w;
  v.dsc.header.h = h;
  v.dsc.header.stride = w * 2;
  v.dsc.data = (const uint8_t *)v.buf;
  v.dsc.data_size = (uint32_t)w * h * 2;
}
'''
assert old_alloc in s
s = s.replace(old_alloc, new_alloc)

s = s.replace('''  const int w = CHIBI_W * v.scale;
  const int h = CHIBI_H * v.scale;''', '''  const int w = v.w;
  const int h = v.h;''')

s = s.replace("chibi_alloc(g_face_chibi, 2);", "chibi_alloc(g_face_chibi, 216, 270);")
s = s.replace("chibi_alloc(g_skin_chibi[i], 1);", "chibi_alloc(g_skin_chibi[i], 96, 120);")

s = s.replace("g_face_frame = box(p, 192, 132, 192, 240, 0x000000, LV_OPA_TRANSP, 0, 0);",
              "g_face_frame = box(p, 172, 118, 216, 270, 0x000000, LV_OPA_TRANSP, 0, 0);")
s = s.replace("g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 192, 378);",
              "g_lbl_skin_name = text(p, T_SKIN_YUSHENG, F_CN, C_SUB, 172, 392);")
s = s.replace("lv_obj_set_width(g_lbl_skin_name, 192);", "lv_obj_set_width(g_lbl_skin_name, 216);")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
