# -*- coding: utf-8 -*-
import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(p, encoding="utf-8").read()
if "#include <SD_MMC.h>" not in s:
    s = s.replace('#include "ota.h"', '#include "ota.h"\n#include <SD_MMC.h>', 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("added SD_MMC include")
else:
    print("already there")
