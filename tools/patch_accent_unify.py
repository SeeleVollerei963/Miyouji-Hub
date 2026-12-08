# -*- coding: utf-8 -*-
"""① 希儿四套统一蓝色系、爱莉希雅六套统一粉色系 ② 爱莉希雅名字缩短以免被裁。"""

import io
import os

ROOT = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
UI = ROOT + r"\watch\src\ui.cpp"
STR = ROOT + r"\watch\src\ui_strings.h"

u = io.open(UI, encoding="utf-8").read()
old = """const uint32_t ACCENT[SKIN_COUNT] = {0x7FB2FF, 0xA8D8FF, 0xFF9DB0, 0xE2E8FF,
                                     0xFFB7D5, 0xFFC8DE, 0xFF9EC4, 0xFFA9CE,
                                     0xFFD3E4, 0xFFB0D2};"""
new = """// 希儿四套：统一蓝；爱莉希雅六套：统一粉
const uint32_t ACCENT[SKIN_COUNT] = {0x7FB2FF, 0x8FC0FF, 0x6FA8F5, 0x9CC9FF,
                                     0xFFB7D5, 0xFFA6CB, 0xFFC2DC, 0xFF9EC4,
                                     0xFFB0D2, 0xFFCBE2};"""
assert old in u
u = u.replace(old, new)

# 背景色调统一：希儿蓝 / 爱莉粉
u = u.replace(
    """    static const lv_opa_t tint_opa[SKIN_COUNT] = {
        LV_OPA_40, LV_OPA_50, LV_OPA_70, LV_OPA_60, LV_OPA_40,
        LV_OPA_40, LV_OPA_50, LV_OPA_50, LV_OPA_40, LV_OPA_40};""",
    """    static const lv_opa_t tint_opa[SKIN_COUNT] = {
        LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50,
        LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50, LV_OPA_50};""",
)
io.open(UI, "w", encoding="utf-8", newline="\n").write(u)

s = io.open(STR, encoding="utf-8").read()
for k, v in (
    ("T_SKIN_ELY1", "初见"),
    ("T_SKIN_ELY2", "誓约"),
    ("T_SKIN_ELY3", "花冠"),
    ("T_SKIN_ELY4", "夜曲"),
    ("T_SKIN_ELY5", "轻舞"),
    ("T_SKIN_ELY6", "晨光"),
):
    import re

    s = re.sub(r'#define %s "[^"]*"' % k, '#define %s "%s"' % (k, v), s)
io.open(STR, "w", encoding="utf-8", newline="\n").write(s)
print("accents unified, names shortened")
