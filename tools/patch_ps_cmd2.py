import io
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()

# k 允许 0..9
s = s.replace("if (k > 4) k = 4;", "if (k > 9) k = 9;")

# 新增 ps 命令（在 P 之前插入），并把原来的 P 保留
anchor = '  } else if (!strcmp(cmd, "P")) {'
assert anchor in s
s = s.replace(anchor, '''  } else if (!strcmp(cmd, "ps")) {
    power_save_apply(!g_psave);
''' + anchor, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ps + k<=9")
