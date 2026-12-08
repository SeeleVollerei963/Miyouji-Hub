# -*- coding: utf-8 -*-
"""修 LV_OPA_45 与 HwStatus 字段名。"""

import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"

ui = ROOT + r"\watch\src\ui.cpp"
s = io.open(ui, encoding="utf-8").read()
s = s.replace(
    "LV_OPA_40, LV_OPA_45, LV_OPA_45, LV_OPA_40, LV_OPA_40};",
    "LV_OPA_40, LV_OPA_50, LV_OPA_50, LV_OPA_40, LV_OPA_40};",
)
io.open(ui, "w", encoding="utf-8", newline="\n").write(s)

mn = ROOT + r"\watch\src\main.cpp"
t = io.open(mn, encoding="utf-8").read()
t = t.replace("if (s.battery < 0) return;", "if (s.battery_pct < 0) return;")
t = t.replace(
    "const bool want = (!s.charging && s.battery <= 20);",
    "const bool want = (!s.charging && s.battery_pct <= 20);",
)
io.open(mn, "w", encoding="utf-8", newline="\n").write(t)
print("fixed")
