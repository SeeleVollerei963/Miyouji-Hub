# -*- coding: utf-8 -*-
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()
if "#include <WiFi.h>" not in s:
    s = s.replace('#include "ota.h"', '#include "ota.h"\n#include <WiFi.h>', 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("added WiFi.h")
else:
    print("already")
