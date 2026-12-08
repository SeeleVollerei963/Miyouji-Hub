# -*- coding: utf-8 -*-
"""补两个漏掉的文案宏。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui_strings.h"
s = io.open(P, encoding="utf-8").read()

add = []
if "T_ALARM_PAGE" not in s:
    add.append('#define T_ALARM_PAGE "闹钟"')
if "T_HOUR " not in s and "T_HOUR\n" not in s:
    add.append('#define T_HOUR "时"')

if add:
    s = s.rstrip("\n") + "\n" + "\n".join(add) + "\n"
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("added", len(add))
