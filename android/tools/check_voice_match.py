import json, os, re, difflib

base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\android\app\src\main"
kt = open(os.path.join(base, r"java\com\seele\agest\MainActivity.kt"), encoding="utf-8").read()
block = re.search(r"private val elysiaPetLines = listOf\((.*?)\n    \)", kt, re.S).group(1)
texts = re.findall(r'"([^"]+)" to', block)
manifest = json.load(open(os.path.join(base, r"assets\voice\elysia\manifest.json"), encoding="utf-8"))
lines = manifest["lines"]

def norm(s):
    return re.sub(r"[\s，。！？、；：,.!?;:~～…\"'“”‘’（）()]", "", s)

for t in texts:
    exact = [x for x in lines if x["text"] == t]
    if exact:
        print("EXACT", exact[0]["id"], exact[0]["duration_ms"], exact[0]["text"])
        continue
    # nearest by normalized
    scored = sorted(lines, key=lambda x: difflib.SequenceMatcher(None, norm(t), norm(x["text"])).ratio(), reverse=True)
    best = scored[0]
    ratio = difflib.SequenceMatcher(None, norm(t), norm(best["text"])).ratio()
    print("MISS", t)
    print("  BEST", best["id"], best["duration_ms"], round(ratio, 3), best["text"])
