import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()

# glyph_dsc 里第 0 项是 .notdef 占位，所以真实字形索引 = bsearch 下标 + 1
old = '''      % (ord(glyphs[0][0]), span))'''
new = '''      % (ord(glyphs[0][0]), span), end="")'''
if old in s:
    s = s.replace(old, new)

s = s.replace(
    '''    a("    {.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 0,"''',
    '''    a("    {.range_start = 0x%04x, .range_length = %d, .glyph_id_start = 1,"''',
)
io.open(p, "w", encoding="utf-8").write(s)
print("patched glyph_id_start -> 1")
