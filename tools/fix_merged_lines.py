import pathlib, re

p = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\watch\src\main.cpp")
text = p.read_text(encoding="utf-8", errors="replace")

TOKENS = ["#define ", "static void ", "static bool ", "static inline ", "static const ",
          "void setup(", "void loop(", "static uint16_t ", "struct ", "class "]

out_lines = []
split_count = 0
for line in text.split("\n"):
    cur = line
    changed = True
    while changed:
        changed = False
        idx_c = cur.find("//")
        if idx_c < 0:
            break
        for tok in TOKENS:
            idx = cur.find(tok, idx_c + 2)
            if idx > 0:
                out_lines.append(cur[:idx].rstrip())
                cur = cur[idx:]
                split_count += 1
                changed = True
                break
    out_lines.append(cur)

p.write_text("\n".join(out_lines), encoding="utf-8")
print("split:", split_count, "lines:", len(out_lines))
