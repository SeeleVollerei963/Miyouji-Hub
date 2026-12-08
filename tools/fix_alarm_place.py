# -*- coding: utf-8 -*-
"""把误插到别的函数里的闹钟判断，搬到 tick() 里。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
s = io.open(P, encoding="utf-8").read()

start = s.find("  // 闹钟：每拍比一次")
assert start > 0, "block not found"
end = s.find("\n  }", s.find("set_expr(EXPR_HAPPY);", start))
assert end > start
end += len("\n  }")
block = s[start:end]
s = s[:start] + s[end:]

# 清掉多余空行
s = s.replace("\n\n\n", "\n\n")

# 插到 tick() 内
tick = s.find("void tick() {")
assert tick > 0
anchor = s.find("  refresh_time();", tick)
assert anchor > 0
s = s[:anchor] + block + "\n\n" + s[anchor:]

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("moved into tick()")
