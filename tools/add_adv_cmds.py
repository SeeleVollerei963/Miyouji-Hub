# -*- coding: utf-8 -*-
"""给串口加 adv / advr 命令，便于验证广播状态。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if '"advr"' in s:
    print("already there")
else:
    anchor = '  } else if (!strcmp(cmd, "i")) {'
    assert anchor in s, "anchor missing"
    add = (
        '  } else if (!strcmp(cmd, "adv")) {\n'
        '    Serial.printf("[ble] advertising=%d\\n", (int)net::adv_state());\n'
        '  } else if (!strcmp(cmd, "advr")) {\n'
        '    net::adv_restart();\n'
    )
    s = s.replace(anchor, add + anchor, 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("adv/advr added")
