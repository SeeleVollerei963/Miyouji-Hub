# -*- coding: utf-8 -*-
"""小人改 RGB565A8（带 alpha），索引 0 真正透明，不再出现深色方块。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

old_alloc = '''  v.buf = (uint16_t *)heap_caps_malloc((size_t)w * h * 2, MALLOC_CAP_SPIRAM);'''
new_alloc = '''  // RGB565 颜色面 + A8 透明度面，索引 0 才能真透明
  v.buf = (uint16_t *)heap_caps_malloc((size_t)w * h * 3, MALLOC_CAP_SPIRAM);'''
assert old_alloc in s
s = s.replace(old_alloc, new_alloc)

s = s.replace('''  v.dsc.header.cf = LV_COLOR_FORMAT_RGB565;''',
              '''  v.dsc.header.cf = LV_COLOR_FORMAT_RGB565A8;''')
s = s.replace('''  v.dsc.header.stride = w * 2;''', '''  v.dsc.header.stride = w * 2;  // 颜色面行宽；alpha 面紧跟在后面''')
s = s.replace('''  v.dsc.data_size = (uint32_t)w * h * 2;''', '''  v.dsc.data_size = (uint32_t)w * h * 3;''')

old_fill = '''      // 索引 0 = 透明：填成页面深色，避免小人后面顶一块纯黑方块
      row[x] = (nib == 0) ? 0x18A4 : pal[nib];'''
new_fill = '''      row[x] = pal[nib];
      alpha[(size_t)y * w + x] = (nib == 0) ? 0 : 255;'''
assert old_fill in s
s = s.replace(old_fill, new_fill)

s = s.replace('''  const uint8_t *px = SKIN_FRAME[skin][expr];''',
              '''  const uint8_t *px = SKIN_FRAME[skin][expr];
  uint8_t *alpha = (uint8_t *)v.buf + (size_t)w * h * 2;''')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
