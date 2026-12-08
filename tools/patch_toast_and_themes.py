# -*- coding: utf-8 -*-
"""去掉开机时的皮肤名 toast；抓图脚本扩到 5 套皮肤。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"

p = ROOT + r"\watch\src\ui.cpp"
s = io.open(p, encoding="utf-8").read()
old = "  toast(T_SKIN_YUSHENG);"
if old in s:
    s = s.replace(old, "  // 开机不弹皮肤名 toast（会压住名字标签）", 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ui.cpp: toast removed")
else:
    print("ui.cpp: toast 已不存在")

g = ROOT + r"\tools\grab_skin_themes.py"
t = io.open(g, encoding="utf-8").read()
t = t.replace('NAMES = ["愈生佑翎", "彼岸双生", "死之律者", "死生之律者"]',
              'NAMES = ["愈生佑翎", "彼岸双生", "死之律者", "死生之律者", "爱莉希雅"]')
t = t.replace("for i in range(4):", "for i in range(5):")
# 5 套时用 3 列布局更紧凑
t = t.replace('sheet = Image.new("RGB", (2 * tw + 36, 2 * th + 60), (8, 7, 12))',
              'cols = 3\nrows = (len(imgs) + cols - 1) // cols\nsheet = Image.new("RGB", (cols * tw + 18, rows * (th + 26) + 14), (8, 7, 12))')
t = t.replace("    c, r = i % 2, i // 2", "    c, r = i % cols, i // cols")
io.open(g, "w", encoding="utf-8", newline="\n").write(t)
print("grab_skin_themes: 5 skins")
