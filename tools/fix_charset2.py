import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()

old = '''    for name in sorted(os.listdir(src_dir)):
        if name.endswith((".h", ".cpp", ".c")):
            with open(os.path.join(src_dir, name), encoding="utf-8", errors="replace") as f:
                text += f.read()'''
new = '''    # 只取 C 字符串字面量里的文字：注释里的历史乱码字符不进来，字形数才不会被污染
    import re as _re
    for name in sorted(os.listdir(src_dir)):
        if name.endswith((".h", ".cpp", ".c")):
            with open(os.path.join(src_dir, name), encoding="utf-8", errors="replace") as f:
                body = f.read()
            for lit in _re.findall(r'"((?:[^"\\\\]|\\\\.)*)"', body):
                text += lit'''

if old in s:
    s = s.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched: charset from string literals only")
else:
    raise SystemExit("pattern not found")
