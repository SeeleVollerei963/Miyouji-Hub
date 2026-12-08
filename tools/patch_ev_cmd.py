# -*- coding: utf-8 -*-
"""串口 ev <文本>：手动触发一条事件/通知，便于不带手机时验证。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if '!strcmp(cmd, "ev")' not in s:
    old = '  } else if (!strcmp(cmd, "al")) {'
    assert old in s
    s = s.replace(
        old,
        """  } else if (!strcmp(cmd, "ev")) {
    ui::push_event(arg ? arg : "测试通知", 0);
    Serial.printf("[ev] 已推事件：%s\\n", arg ? arg : "测试通知");
""" + old,
        1,
    )
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("ev command added")
