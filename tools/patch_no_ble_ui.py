# -*- coding: utf-8 -*-
"""① 限制 Wire.begin 重试次数（避免 i2c-ng 被打到 INVALID_STATE 死循环）
   ② 状态栏去掉蓝牙点（BLE 已移除）"""
import io
import re

L = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(L, encoding="utf-8").read()
if "g_bus_begin_tries" not in s:
    s = s.replace(
        "void start_ble() {",
        "int g_bus_begin_tries = 0;\n\nvoid start_ble() {",
        1,
    )
    s = re.sub(r"Wire\.begin\(IIC_SDA, IIC_SCL\);",
               'if (g_bus_begin_tries < 3) { g_bus_begin_tries++; Wire.begin(IIC_SDA, IIC_SCL); }',
               s)
io.open(L, "w", encoding="utf-8", newline="\n").write(s)
print("link.cpp: bus begin rate-limited")

U = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\ui.cpp"
u = io.open(U, encoding="utf-8").read()
n = 0
for pat in [r'g_lbl_ble = text\([^;]*\);\n', r'g_dot_ble = dot\([^;]*\);\n']:
    u, k = re.subn(pat, "", u)
    n += k
io.open(U, "w", encoding="utf-8", newline="\n").write(u)
print("ui.cpp: removed ble indicators", n)
