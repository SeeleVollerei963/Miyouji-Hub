# -*- coding: utf-8 -*-
"""触摸复位阈值放宽 + 事件拉取打点。"""
import io

M = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(M, encoding="utf-8").read()

pairs = [
    ("  if ((now_ms - last_poll) < 15) {", "  if ((now_ms - last_poll) < 20) {"),
    ("    if (++fails >= 3 && (now_ms - last_recover) > 500) {",
     "    if (++fails >= 6 && (now_ms - last_recover) > 2000) {"),
    ('      fails = 0;\n      last_recover = now_ms;',
     '      last_recover = now_ms;'),
    ('      Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\\n", (unsigned)fails, (unsigned)++nrec);',
     '      Serial.printf("[tp] 连续读失败 %u 次，第 %u 次硬复位\\n", (unsigned)fails, (unsigned)++nrec);\n'
     '      fails = 0;'),
]
for a, b in pairs:
    assert a in s, a[:50]
    s = s.replace(a, b)

io.open(M, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp ok")

L = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
c = io.open(L, encoding="utf-8").read()
old = '''  g_seq = doc["seq"] | g_seq;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {'''
assert old in c
c = c.replace(old, '''  g_seq = doc["seq"] | g_seq;
  int n = 0;
  for (JsonObject ev : doc["events"].as<JsonArray>()) {''')
old2 = '''    if (text[0]) ui::push_event(text, ev["kind"] | 2);
  }'''
assert old2 in c
c = c.replace(old2, '''    if (text[0]) {
      ui::push_event(text, ev["kind"] | 2);
      n++;
    }
  }
  Serial.printf("[events] seq=%d new=%d\\n", g_seq, n);''')
io.open(L, "w", encoding="utf-8", newline="\n").write(c)
print("link.cpp ok")
