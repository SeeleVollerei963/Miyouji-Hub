import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
if "bool power_save_on()" not in s:
    i = s.find("static void power_save_apply(")
    assert i > 0
    add = """bool power_save_on() { return g_power_save; }

void power_save_toggle() {
  power_save_apply(!g_power_save);
  ui::set_power(g_power_save);
}

"""
    s = s[:i] + add + s[i:]
    # 自动逻辑里也要同步 UI
    s = s.replace("      power_save_apply(true);", "      power_save_apply(true);\n      ui::set_power(true);")
    s = s.replace("      power_save_apply(false);", "      power_save_apply(false);\n      ui::set_power(false);")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("main power hooks")
