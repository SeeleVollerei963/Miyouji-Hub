# -*- coding: utf-8 -*-
"""boot 时打印复位原因，便于判断 AOD 里是不是在偷偷重启。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if "rst_reason" in s:
    print("already")
else:
    anchor = "void setup() {"
    assert anchor in s
    ins = (
        'void setup() {\n'
        '  Serial.printf("[boot] rst_reason=%d heap=%u\\n", (int)esp_reset_reason(),\n'
        '                (unsigned)ESP.getFreeHeap());'
    )
    s = s.replace(anchor, ins, 1)
    if "#include <esp_system.h>" not in s:
        s = s.replace("#include <esp_sleep.h>", "#include <esp_sleep.h>\n#include <esp_system.h>", 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("boot reason added")
