# -*- coding: utf-8 -*-
"""FT3168 复位策略 v2：阈值 20 次/5s，日志降噪。"""
import io

M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(M, encoding="utf-8").read()

pairs = [
    ("    if (++fails >= 6 && (now_ms - last_recover) > 2000) {",
     "    if (++fails >= 20 && (now_ms - last_recover) > 5000) {"),
    ('      Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\\n", (unsigned)fails, (unsigned)++nrec);',
     '      nrec++;\n'
     '      if (nrec <= 3 || (nrec % 10) == 0) {\n'
     '        Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\\n", (unsigned)fails, (unsigned)nrec);\n'
     '      }'),
]
for a, b in pairs:
    assert a in s, a[:56]
    s = s.replace(a, b)

io.open(M, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
