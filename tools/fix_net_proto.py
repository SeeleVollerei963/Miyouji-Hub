import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
# 先删掉匿名命名空间里的前置声明
s = s.replace("void start_wifi();\nvoid wifi_suspend();\n\nclass ServerCB", "class ServerCB", 1)
# 在 namespace net { 之后插入
anchor = "namespace net {\n"
assert anchor in s
s = s.replace(anchor, anchor + "\nvoid start_wifi();\nvoid wifi_suspend();\n", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("prototypes moved to namespace scope")
