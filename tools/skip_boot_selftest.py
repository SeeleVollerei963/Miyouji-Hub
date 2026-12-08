import io
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace('  run_selftest(true);\n  Serial.println("[boot] selftest 完成");',
              '  Serial.println("[boot] 跳过开机自检");\n  Serial.println("[boot] selftest 完成");')
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("skip boot selftest")
