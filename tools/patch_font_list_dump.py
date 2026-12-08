import io

p = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(p, encoding="utf-8", errors="replace").read()

anchor = '    const int32_t probe[] = {0x6811, 0x8102, 0x59D4, 0x6258, 0x0041, 0x0031};'
add = '''    Serial.print("[font] list head:");
    for (int i = 0; i < 8 && i < (int)c->list_length; i++)
      Serial.printf(" %04X", (unsigned)c->unicode_list[i]);
    Serial.printf("  (len=%d)\\n", (int)c->list_length);
'''
if "list head" not in s:
    s = s.replace(anchor, add + anchor, 1)
    io.open(p, "w", encoding="utf-8").write(s)
    print("patched list head dump")
else:
    print("already")
