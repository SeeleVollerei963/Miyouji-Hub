import json, re, pathlib, sys

ROOT = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
SRC = ROOT / "android/app/src/main/java/com/seele/agest"
ASSETS = ROOT / "android/app/src/main/assets/voice"
CHARS = ["seele", "elysia", "seele_black"]

def norm(s: str) -> str:
    return re.sub(r'[\s，。！？、；：,.!?;:~～…"\'“”‘’（）()「」『』《》【】〔〕—－·♪]', '', s)

# collect speak/speakLocal/lineFor literals with file:line
lines = []
for f in SRC.glob("*.kt"):
    for i, raw in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r'speakLocal\("([^"]{2,})"\)', raw):
            lines.append((f.name, i, "local", m.group(1)))
        for m in re.finditer(r'speak\("([^"]{2,})"\)', raw):
            lines.append((f.name, i, "speak", m.group(1)))
        for m in re.finditer(r'careSay\("([^"]{2,})"(?:,\s*"([^"]{2,})")?\)', raw):
            lines.append((f.name, i, "speak", m.group(2) or m.group(1)))
        for m in re.finditer(r'lineFor\("([^"]{2,})",\s*"([^"]{2,})"\)', raw):
            lines.append((f.name, i, "seele", m.group(1)))
            lines.append((f.name, i, "elysia", m.group(2)))

man = {}
for c in CHARS:
    p = ASSETS / c / "manifest.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    man[c] = {norm(x["text"]): x.get("id") for x in data["lines"]}

missing = {}
for fname, ln, who, text in lines:
    targets = CHARS if who in ("speak", "local") else [who]
    for c in targets:
        if norm(text) not in man[c]:
            missing.setdefault((c, text), []).append(f"{fname}:{ln}")

print(f"collected {len(lines)} literals; missing {len(missing)} (char,text) pairs")
for (c, text), where in sorted(missing.items()):
    print(f"{c}\t{text}\t{','.join(where)}")

out = pathlib.Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\.tools\missing_lines.json")
out.write_text(json.dumps([{"character": c, "text": t, "where": w} for (c, t), w in missing.items()], ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", out)
