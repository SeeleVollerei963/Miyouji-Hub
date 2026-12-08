# -*- coding: utf-8 -*-
"""把 bd 命令改走 net::clear_bonds()，并在 link 模块实现它。"""

import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src"

# main.cpp：用 net::clear_bonds() 替换直接调用 NimBLEDevice
p_main = ROOT + r"\main.cpp"
s = io.open(p_main, encoding="utf-8").read()
start = s.find('} else if (!strcmp(cmd, "bd")) {')
if start >= 0:
    end = s.find('} else if (!strcmp(cmd, "adv")) {', start)
    if end > start:
        s = s[:start] + '} else if (!strcmp(cmd, "bd")) {\n    net::clear_bonds();\n  ' + s[end:]
io.open(p_main, "w", encoding="utf-8", newline="\n").write(s)

# link.h：声明
p_h = ROOT + r"\link.h"
h = io.open(p_h, encoding="utf-8").read()
if "clear_bonds" not in h:
    h = h.replace("void adv_restart();", "void adv_restart();\nvoid clear_bonds();", 1)
io.open(p_h, "w", encoding="utf-8", newline="\n").write(h)

# link.cpp：实现
p_c = ROOT + r"\link.cpp"
c = io.open(p_c, encoding="utf-8").read()
if "void clear_bonds()" not in c:
    impl = (
        "void clear_bonds() {\n"
        "  int n = NimBLEDevice::getNumBonds();\n"
        "  NimBLEDevice::deleteAllBonds();\n"
        '  Serial.printf("[ble] 已清除配对记录 %d 条\\n", n);\n'
        '  Serial.println("[ble] 手机端也请删除配对后重试");\n'
        "}\n\n"
        "void adv_restart() {"
    )
    c = c.replace("void adv_restart() {", impl, 1)
io.open(p_c, "w", encoding="utf-8", newline="\n").write(c)
print("clear_bonds wired")
