# -*- coding: utf-8 -*-
"""WiFi 连上瞬间立刻拉一次 /events（不等 60 秒轮询）。"""

import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()

old = '''    g_wifi_conn = true;
    Serial.printf("[wifi] up %s\\n", WiFi.localIP().toString().c_str());'''
new = '''    g_wifi_conn = true;
    g_next_events_check = 0;  // 刚连上就先拉一次，别等 60 秒
    Serial.printf("[wifi] up %s\\n", WiFi.localIP().toString().c_str());'''
assert old in s, "anchor not found"
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("events immediate on wifi up")
