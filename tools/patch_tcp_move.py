import io
P = r"watch/src/link.cpp"
s = io.open(P, encoding="utf-8").read()
start = s.find("void tcp_test() {")
end = s.find("void http_get_events()", start)
block = s[start:end]
s = s[:start] + s[end:]
anchor = "void set_host(const char *h) {"
assert anchor in s
s = s.replace(anchor, block + anchor, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("tcp_test moved into net namespace")
