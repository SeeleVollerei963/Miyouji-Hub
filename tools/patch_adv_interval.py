# -*- coding: utf-8 -*-
"""② BLE 广播间隔拉到 1 秒（默认 ~30-60ms，空口与功耗都浪费）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()

if "setMinInterval(1600)" not in s:
    anchor = '  adv->enableScanResponse(true);'
    assert anchor in s
    s = s.replace(anchor,
                  '  adv->enableScanResponse(true);\n'
                  '  // 广播间隔 1600 × 0.625ms = 1 秒：连接稍慢一点，但空闲功耗低很多\n'
                  '  adv->setMinInterval(1600);\n'
                  '  adv->setMaxInterval(1600);', 1)
    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("adv interval 1s ok")
else:
    print("already")
