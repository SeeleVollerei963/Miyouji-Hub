import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
s = s.replace("""        if (arg && sscanf(arg, "%d %d", &tx, &ty) == 2) {""",
              """        if (cursor && sscanf(cursor, "%d %d", &tx, &ty) == 2) {""")
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tap parses remaining cursor")
