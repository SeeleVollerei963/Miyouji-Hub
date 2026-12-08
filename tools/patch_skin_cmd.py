# -*- coding: utf-8 -*-
"""串口加 k <0-3> 切皮肤，方便抓四套主题图。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

anchor = '  } else if (!strcmp(cmd, "g")) {'
assert anchor in s

block = '''  } else if (!strcmp(cmd, "k") && arg) {
    int k = atoi(arg);
    if (k < 0) k = 0;
    if (k >= ui::SKIN_COUNT) k = ui::SKIN_COUNT - 1;
    ui::set_skin(k);
    Serial.printf("[cmd] 皮肤 = %d\\n", k);
'''
s = s.replace(anchor, block + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
