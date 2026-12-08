# -*- coding: utf-8 -*-
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()
anchor = '  if (!strcmp(name, "expedition.end")) return "派遣完成";'
assert anchor in s
extra = (
    anchor
    + '\n  if (!strcmp(name, "watch.wake")) return "手表唤醒";'
    + '\n  if (!strcmp(name, "watch.boot")) return "手表开机";'
    + '\n  if (!strcmp(name, "watch.sleep")) return "手表休眠";'
)
s = s.replace(anchor, extra, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
