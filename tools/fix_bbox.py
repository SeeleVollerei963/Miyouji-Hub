import io
p = r"watch/src/ui.cpp"
s = io.open(p, encoding="utf-8").read()
s = s.replace("#define CHIBI_CX0 4", "#define CHIBI_CX0 0")
s = s.replace("#define CHIBI_CX1 92", "#define CHIBI_CX1 128")
s = s.replace("#define CHIBI_CY1 118", "#define CHIBI_CY1 160")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("bbox -> full 128x160")
