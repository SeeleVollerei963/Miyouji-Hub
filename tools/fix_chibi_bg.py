import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(p, encoding="utf-8", errors="replace").read()

old = """      uint8_t nib = (idx & 1) ? (b & 0x0F) : (uint8_t)(b >> 4);
      row[x] = pal[nib];"""
new = """      uint8_t nib = (idx & 1) ? (b & 0x0F) : (uint8_t)(b >> 4);
      // 索引 0 = 透明：填成页面深色，避免小人后面顶一块纯黑方块
      row[x] = (nib == 0) ? 0x14121E : pal[nib];"""

if old in s and "0x14121E" not in s:
    s = s.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched chibi transparent -> dark bg")
else:
    print("already patched or pattern missing")
