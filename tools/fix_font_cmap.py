import io, re

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()

# LVGL 的 SPARSE_TINY 用 "相对码点" 做二分查找：unicode_list 里必须是 ord(ch) - range_start，
# 原来写的是绝对码点，所以 bsearch 全失败（汉字全查不到 → 豆腐块/空）。
old_list = """    for ch, _ in glyphs:
        row.append(f"0x{ord(ch):04x},")"""
new_list = """    base = ord(glyphs[0][0])
    for ch, _ in glyphs:
        row.append(f"0x{ord(ch) - base:04x},")"""
if old_list in s:
    s = s.replace(old_list, new_list)
else:
    raise SystemExit("list emit pattern not found")

# range_start 用最小码点，range_length 用最大相对值+1（SPARSE 下不参与查找，但保持一致更安全）
old_cmap = '.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 0,' % (
    ord("·"),
    200,
)
s = re.sub(
    r"\.range_start = 0x[0-9a-fA-F]{4}, \.range_length = \d+",
    ".range_start = base, .range_length = span",
    s,
)

io.open(p, "w", encoding="utf-8").write(s)
print("patched unicode_list to relative code points")
