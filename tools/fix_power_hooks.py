import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("bool power_save_on() { return g_power_save; }", "static void power_save_apply(bool on);\n\nbool power_save_on() { return g_psave; }")
s = s.replace("  power_save_apply(!g_power_save);\n  ui::set_power(g_power_save);", "  power_save_apply(!g_psave);\n  ui::set_power(g_psave);")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("fixed g_psave + fwd decl")
