import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
anchor = "namespace {\n"
assert anchor in s
s = s.replace(anchor, anchor + "\nvoid wifi_suspend();\n", 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("fwd decl inside anon ns")
