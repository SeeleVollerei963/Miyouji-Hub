# -*- coding: utf-8 -*-
"""尝试把被 GBK 误解的 UTF-8 中文还原：text.encode('gbk').decode('utf-8')，逐行做，失败的行原样保留。"""
import io
import sys

P = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

out = []
fixed = 0
for line in s.split("\n"):
    try:
        cand = line.encode("gbk").decode("utf-8")
        if cand != line:
            fixed += 1
        out.append(cand)
    except Exception:
        out.append(line)

res = "\n".join(out)
io.open(P, "w", encoding="utf-8", newline="\n").write(res)
print("lines repaired:", fixed)
