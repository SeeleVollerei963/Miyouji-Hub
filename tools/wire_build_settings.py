import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
old = "  build_alarm();\n  build_overlays();"
new = "  build_alarm();\n  build_settings();\n  build_overlays();"
assert old in s, "anchor missing"
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("build_settings wired")
