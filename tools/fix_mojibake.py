import io, sys, pathlib

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
raw = p.read_bytes()
text = raw.decode("utf-8", errors="replace")

fixed_lines = []
bad = 0
for line in text.split("\n"):
    if any(ord(ch) > 127 for ch in line):
        try:
            candidate = line.encode("gbk").decode("utf-8")
            # 只有回译结果"更像正常中文"才采用：不含常见乱码字符
            if not any(ch in candidate for ch in "锛鐨銆鏄鍜涓缂撳彇涓"):
                fixed_lines.append(candidate)
                continue
        except Exception:
            pass
        bad += 1
    fixed_lines.append(line)

out = "\n".join(fixed_lines)
p.write_bytes(out.encode("utf-8"))
print("lines:", len(fixed_lines), "unrepaired:", bad)
