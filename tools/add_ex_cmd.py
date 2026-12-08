import io
p = r"watch/src/main.cpp"
s = io.open(p, encoding="utf-8").read()
if "g_expr_lock" not in s:
    i = s.find('} else if (!strcmp(cmd, "P")) {')
    assert i > 0
    add = '''} else if (!strcmp(cmd, "ex")) {
    const int e = arg ? atoi(arg) : 0;
    g_expr_lock = (e >= 0 && e < 7) ? e : -1;
    if (g_expr_lock >= 0) ui::set_expr(g_expr_lock);
    Serial.printf("[ex] 表情锁定=%d\\n", g_expr_lock);
  '''
    s = s[:i] + add + s[i:]
    # 声明
    j = s.find('#include "ui.h"')
    s = s[:j] + "static int g_expr_lock = -1;\n" + s[j:]
    # loop 里每帧下发锁定表情
    k = s.find("  ui::tick();")
    if k > 0:
        s = s[:k] + "  if (g_expr_lock >= 0) ui::set_expr(g_expr_lock);\n" + s[k:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ex command added")
