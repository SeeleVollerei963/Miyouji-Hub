import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()

old = '''    a("    {.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 0,"
      % (ord(glyphs[0][0]), len(glyphs)))'''
new = '''    # 关键：LVGL 的 get_glyph_dsc_id 对 SPARSE 也先做 "rcp >= range_length -> continue"，
    # 所以 range_length 必须是 "码点跨度"（max-base+1），不能是字形个数。
    span = ord(glyphs[-1][0]) - ord(glyphs[0][0]) + 1
    a("    {.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 0,"
      % (ord(glyphs[0][0]), span))'''

if old in s:
    s = s.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched range_length -> codepoint span")
else:
    raise SystemExit("cmap emit block not found")
