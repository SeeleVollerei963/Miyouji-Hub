# -*- coding: utf-8 -*-
"""set_host/set_token 被插进了匿名命名空间（内部链接）→ 移到 net 命名空间收尾处。"""
import io

P = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\link.cpp"
s = io.open(P, encoding="utf-8").read()

block = '''void set_host(const char *h) {
  if (h && h[0]) g_prefs.putString("host", h);
}

void set_token(const char *t) {
  if (t && t[0]) g_prefs.putString("token", t);
}

'''
assert block in s
s = s.replace(block, "", 1)

tail = "}  // namespace net"
i = s.rfind(tail)
assert i > 0
s = s[:i] + '''void set_host(const char *h) {
  if (h && h[0]) g_prefs.putString("host", h);
}

void set_token(const char *t) {
  if (t && t[0]) g_prefs.putString("token", t);
}

''' + s[i:]

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("moved")
