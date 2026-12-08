# -*- coding: utf-8 -*-
"""接上功耗记录：include、begin、tick、串口命令 pr/pc/pm。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

if '#include "powerlog.h"' not in s:
    s = s.replace('#include "ota.h"', '#include "ota.h"\n#include "powerlog.h"', 1)

# begin：SD 初始化之后
anchor = "  hw::init_buttons();"
assert anchor in s
if "powerlog::begin()" not in s:
    s = s.replace(anchor, anchor + "\n  powerlog::begin();", 1)

# tick：loop 里 ui::tick 之后
old_tick = "  ui::tick();"
assert old_tick in s
if "powerlog::tick();" not in s:
    s = s.replace(old_tick, old_tick + "\n  powerlog::tick();", 1)

# 串口命令：插在 `} else if (!strcmp(cmd, "o")) {` 之前
cmd_anchor = '  } else if (!strcmp(cmd, "o")) {'
cmds = '''  } else if (!strcmp(cmd, "pr")) {
    powerlog::dump(arg ? atoi(arg) : 200);
  } else if (!strcmp(cmd, "pc")) {
    powerlog::clear();
  } else if (!strcmp(cmd, "pm") && arg) {
    powerlog::set_interval((uint32_t)atoi(arg) * 1000u);
    Serial.printf("[pwr] 记录间隔 %u 秒\\n", (unsigned)(powerlog::interval() / 1000));
'''
if '!strcmp(cmd, "pr")' not in s:
    s = s.replace(cmd_anchor, cmds + cmd_anchor, 1)

# help 补一行
if "pr / pc / pm" not in s:
    s = s.replace('"[ota]  o <url>', '"pr / pc / pm\\n  [ota]  o <url>', 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("wired powerlog")
