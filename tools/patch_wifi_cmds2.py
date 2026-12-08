import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
# 保留原始行副本（next_tok 会把 line 就地切成多段）
old = """void serial_cmd(char *line) {
  char *cursor = line;"""
new = """void serial_cmd(char *line) {
  char raw[160];
  strncpy(raw, line, sizeof(raw) - 1);
  raw[sizeof(raw) - 1] = 0;
  char *cursor = line;"""
assert old in s
s = s.replace(old, new, 1)
s = s.replace('if (sscanf(line, "%*s %32s %64s", ssid, pwd) == 2) {',
              'if (sscanf(raw, "%*s %32s %64s", ssid, pwd) == 2) {', 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("raw copy + n parse fixed")
