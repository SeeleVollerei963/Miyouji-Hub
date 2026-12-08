import io
p = r"watch/src/main.cpp"
lines = io.open(p, encoding="utf-8").read().split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("void serial_cmd(char *line) {"))
end = next(i for i in range(start, len(lines)) if lines[i] == "}")
new = io.open(r"tools/new_serial_cmd.txt", encoding="utf-8").read().rstrip("\n").split("\n")
out = lines[:start] + new + lines[end + 1:]
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("serial_cmd replaced, removed", end - start + 1, "lines ->", len(new))
