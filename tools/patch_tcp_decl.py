import io
P = r"watch/src/link.h"
s = io.open(P, encoding="utf-8").read()
if "tcp_test" not in s:
    s = s.replace("void set_host(const char *host);",
                  "void tcp_test();\nvoid set_host(const char *host);", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("declared")
