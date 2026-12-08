# -*- coding: utf-8 -*-
"""串口参数支持引号（热点 SSID 带空格：n "YANG 0410" 6D4g9^69）。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp"
s = io.open(P, encoding="utf-8").read()

helper = '''// 串口参数切分：支持 "带 空格 的 SSID"
static char *next_tok(char **pp) {
  char *p = *pp;
  while (*p == ' ' || *p == '\\t') p++;
  if (!*p) {
    *pp = p;
    return nullptr;
  }
  char *out;
  if (*p == '"') {
    out = ++p;
    while (*p && *p != '"') p++;
    if (*p) *p++ = 0;
  } else {
    out = p;
    while (*p && *p != ' ' && *p != '\\t') p++;
    if (*p) *p++ = 0;
  }
  *pp = p;
  return out;
}

void serial_cmd(char *line) {'''

old_head = "void serial_cmd(char *line) {"
assert old_head in s
s = s.replace(old_head, helper, 1)

old_tok = '''  char *cmd = strtok(line, " \\t");
  if (!cmd) return;
  char *arg = strtok(nullptr, " \\t");'''
assert old_tok in s, "tokenizer block not found"
s = s.replace(old_tok, '''  char *cursor = line;
  char *cmd = next_tok(&cursor);
  if (!cmd) return;
  char *arg = next_tok(&cursor);''')

old_pwd = '    char *pwd = strtok(nullptr, " \\t");'
assert old_pwd in s
s = s.replace(old_pwd, "    char *pwd = next_tok(&cursor);")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("main.cpp ok")
