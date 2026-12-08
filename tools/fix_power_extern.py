import io
P = r"watch/src/ui.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("static bool g_power_on = false;\nextern bool power_save_on();\nextern void power_save_toggle();",
              "static bool g_power_on = false;")
assert "extern bool power_save_on();\nextern void power_save_toggle();" not in s
i = s.find("namespace ui {")
assert i > 0
s = s[:i] + "extern bool power_save_on();\nextern void power_save_toggle();\n\n" + s[i:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("externs at global scope")
