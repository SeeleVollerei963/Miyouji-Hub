# -*- coding: utf-8 -*-
"""powerlog: t_s 改成开机绝对秒数；marker 写失败时打日志。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\powerlog.cpp"
s = io.open(P, encoding="utf-8").read()

pairs = [
    ("(unsigned long)((millis() - g_boot_ms) / 1000),", "(unsigned long)(millis() / 1000),"),
    ('f.printf("#AB,%lu,%s\\n", (unsigned long)((millis() - g_boot_ms) / 1000), tag ? tag : "");',
     'f.printf("#AB,%lu,%s\\n", (unsigned long)(millis() / 1000), tag ? tag : "");'),
    ('  File f = SD_MMC.open(PATH, FILE_APPEND);\n  if (!f) return;\n  f.printf("#AB',
     '  File f = SD_MMC.open(PATH, FILE_APPEND);\n'
     '  if (!f) {\n'
     '    Serial.printf("[pwr] marker 写入失败：%s\\n", tag ? tag : "");\n'
     '    return;\n'
     '  }\n  f.printf("#AB'),
]
for a, b in pairs:
    assert a in s, a[:60]
    s = s.replace(a, b, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("powerlog fixed")
