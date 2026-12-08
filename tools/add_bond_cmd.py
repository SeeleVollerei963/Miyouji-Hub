# -*- coding: utf-8 -*-
"""加串口命令 bd：清空 BLE 配对/绑定记录（解决手机端 133 的旧配对问题）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

anchor = '  } else if (!strcmp(cmd, "adv")) {'
assert anchor in s, "anchor adv missing"

block = '''  } else if (!strcmp(cmd, "bd")) {
    int n = NimBLEDevice::getNumBonds();
    NimBLEDevice::deleteAllBonds();
    Serial.printf("[ble] 已清除配对记录 %d 条\\n", n);
    Serial.println("[ble] 请到手机系统蓝牙里删除 Seele / 44:BD:8D:78:77:11 后重新配对");
'''

s = s.replace(anchor, block + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("bd command added")
