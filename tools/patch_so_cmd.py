# -*- coding: utf-8 -*-
"""设置页开关命令从 o 改成 so（o 已被 OTA 占用）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

old = '  } else if (!strcmp(cmd, "o")) {\n    ui::open_settings(!ui::m.settings_open);'
new = '  } else if (!strcmp(cmd, "so")) {\n    ui::open_settings(!ui::m.settings_open);'

if old in s:
    s = s.replace(old, new, 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("renamed o -> so")
elif 'strcmp(cmd, "so")' in s:
    print("already so")
else:
    print("anchor missing!")
