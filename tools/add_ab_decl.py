# -*- coding: utf-8 -*-
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()
if "static void ab_start();" not in s:
    s = s.replace('#include "powerlog.h"',
                  '#include "powerlog.h"\n\nstatic void ab_start();\nstatic void ab_tick();', 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("forward decl added")
else:
    print("already")
