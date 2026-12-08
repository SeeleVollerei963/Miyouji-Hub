import io
P = r"watch/src/main.cpp"
s = io.open(P, encoding="utf-8").read()
old = """  } else if (!strcmp(cmd, "tap")) {
      int tx = 0, ty = 0;
      if (cursor && sscanf(cursor, "%d %d", &tx, &ty) == 2) {
        Serial.printf("[tap-cmd] %d,%d\\n", tx, ty);
        handle_tap(tx, ty);
      }
    } else if (!strcmp(cmd, "P")) {"""
new = """  } else if (!strcmp(cmd, "tap")) {
    const int tx = arg ? atoi(arg) : 0;
    char *arg2 = next_tok(&cursor);
    const int ty = arg2 ? atoi(arg2) : 0;
    Serial.printf("[tap-cmd] %d,%d\\n", tx, ty);
    handle_tap(tx, ty);
  } else if (!strcmp(cmd, "P")) {"""
assert old in s
s = s.replace(old, new, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tap cmd rewritten")
