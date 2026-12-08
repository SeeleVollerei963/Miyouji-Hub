import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
decl = "static int16_t g_tp_last_x = 0, g_tp_last_y = 0;\n"
s = s.replace(decl, "", 1)  # 删掉 309 行那份
i = s.find("static void ft_read(")
if i < 0:
    i = s.find("static bool ft_read(")
assert i > 0
s = s[:i] + decl + "\n" + s[i:]
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("moved decl before ft_read")
