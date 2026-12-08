import pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
s = p.read_text(encoding="utf-8", errors="replace")

# 开机自检页只停留 5 秒，然后收起来露出表盘（原来一直 open 着，把表盘盖住了）
anchor = "  poll_serial();\n"
add = """  // 自检页 5 秒后自动收起（否则一直盖在表盘上）
  static bool selftest_closed = false;
  if (!selftest_closed && (int32_t)(millis() - 5000) > 0) {
    selftest_closed = true;
    ui::open_selftest(false);
    Serial.println("[ui] selftest closed, face page shown");
  }

"""
if "selftest_closed" not in s:
    idx = s.find(anchor)
    s = s[:idx] + add + s[idx:]
    p.write_text(s, encoding="utf-8")
    print("patched: selftest auto-close @5s")
else:
    print("already patched")
