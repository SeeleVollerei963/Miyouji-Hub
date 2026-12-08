# -*- coding: utf-8 -*-
"""串口 ps 切换省电模式（复用 p 命令的参数）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

old = """    case 'P': {
      power_save_apply(!g_psave);
      break;
    }
"""
assert old in s
s = s.replace(old, "")

old2 = "    case 'p': {"
assert old2 in s
new2 = """    case 'p': {
      if (arg && (arg[0] == 's' || arg[0] == 'S')) {
        power_save_apply(!g_psave);
        break;
      }"""
s = s.replace(old2, new2, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ps command")
