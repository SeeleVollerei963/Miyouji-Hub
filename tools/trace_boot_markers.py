import io
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""  ui::init();
  run_selftest(true);""",
"""  Serial.println("[boot] ui::init 前");
  ui::init();
  Serial.printf("[boot] ui::init 后 heap=%u psram=%u\\n", (unsigned)ESP.getFreeHeap(), (unsigned)ESP.getFreePsram());
  run_selftest(true);
  Serial.println("[boot] selftest 完成");""")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("markers added")
