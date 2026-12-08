import io, re
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("void selftest_set(int idx, bool ok) {\n  if (idx < 0 || idx >= 8) return;",
              "void selftest_set(int idx, bool ok) {\n  if (idx < 0 || idx >= 8 || !g_selftest_lbl[idx]) return;")
s = s.replace("void open_selftest(bool on) {\n  m.selftest_open = on;",
              "void open_selftest(bool on) {\n  m.selftest_open = on;\n  if (!g_selftest) return;")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("selftest guarded")
