import io, re, sys

sys.stdout.reconfigure(encoding="utf-8")
s = io.open(
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp",
    encoding="utf-8",
    errors="replace",
).read()
cmds = sorted(set(re.findall(r'!strcmp\(cmd, "(.)"\)', s)))
print("cmd chars:", " ".join(cmds))
