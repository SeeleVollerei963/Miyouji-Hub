# -*- coding: utf-8 -*-
"""底部按钮/悬浮窗再收一点，躲开底部圆角；加 t 命令验证悬浮窗。"""
import io

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = ROOT + r"\watch\src\ui.cpp"
MAIN = ROOT + r"\watch\src\main.cpp"

u = io.open(UI, encoding="utf-8").read()
pairs = [
    ("lv_obj_t *btn = box(p, MARGIN, 448, W - MARGIN * 2, 40, accent(), LV_OPA_30, 20, accent());",
     "lv_obj_t *btn = box(p, MARGIN + 12, 446, W - (MARGIN + 12) * 2, 40, accent(), LV_OPA_30, 20,\n"
     "                      accent());"),
    ("g_toast = box(g_scr, 56, H - 120, W - 112, 34, 0x000000, LV_OPA_60, 17, 0);",
     "g_toast = box(g_scr, 66, H - 128, W - 132, 34, 0x000000, LV_OPA_60, 17, 0);"),
    ('lv_obj_set_width(t, W - 80);', 'lv_obj_set_width(t, W - 132);'),
]
for a, b in pairs:
    assert a in u, a
    u = u.replace(a, b)
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)
print("ui.cpp ok")

m = io.open(MAIN, encoding="utf-8").read()
if 'strcmp(cmd, "t")' not in m:
    m = m.replace('  } else if (!strcmp(cmd, "o")) {',
                  '  } else if (!strcmp(cmd, "t")) {\n'
                  '    ui::toast("悬浮窗测试");\n'
                  '    Serial.println("[cmd] toast");\n'
                  '  } else if (!strcmp(cmd, "o")) {')
    m = m.replace('  Serial.println("  o           打开/关闭设置页");',
                  '  Serial.println("  o           打开/关闭设置页");\n'
                  '  Serial.println("  t           弹一个测试悬浮窗");')
    io.open(MAIN, "w", encoding="utf-8", newline="\n").write(m)
    print("main.cpp ok")
