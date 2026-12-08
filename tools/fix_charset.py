import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\tools\gen_watch_assets.py"
s = io.open(p, encoding="utf-8").read()

old = '''def collect_charset():
    text = ""
    for name in ("ui_strings.h",):
        with open(os.path.join(WATCH, "src", name), encoding="utf-8") as f:
            text += f.read()'''
new = '''def collect_charset():
    # 扫描 src 下全部源码：界面文案写在 ui_strings.h，但 ui.cpp 里还有不少内联字面量，
    # 只扫一个文件会漏字（日期"月/周/四"、倒计时"分/前"就是这么丢的）。
    text = ""
    src_dir = os.path.join(WATCH, "src")
    for name in sorted(os.listdir(src_dir)):
        if name.endswith((".h", ".cpp", ".c")):
            with open(os.path.join(src_dir, name), encoding="utf-8", errors="replace") as f:
                text += f.read()'''

if old in s:
    s = s.replace(old, new)
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched: scan all src files for charset")
else:
    raise SystemExit("collect_charset pattern not found")
