import re, json, io, os, glob
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
kt_files = glob.glob(os.path.join(base, r"android\app\src\main\java\com\seele\agest\*.kt"))
texts = set()
speak_calls = 0
for f in kt_files:
    s = io.open(f, encoding="utf-8").read()
    # speak("...") / speakLine("...") / playText(..., "...")
    for m in re.finditer(r'(?:speak|speakLine|speakText|playText)\s*\([^)]*?"([^"\n]{2,80})"', s):
        texts.add(m.group(1).strip()); speak_calls += 1
    # arrays assigned to lines/texts vars
    for m in re.finditer(r'(?:val|private val)\s+(\w*(?:[Ll]ines|Texts|Greetings|Phrases))\s*=\s*(?:listOf|arrayOf|mutableListOf)\((.*?)\)\s*\n', s, re.S):
        for t in re.findall(r'"([^"\n]{2,80})"', m.group(2)):
            texts.add(t.strip())
# rules.json
rules = json.load(io.open(os.path.join(base, r"android\app\src\main\assets\voice\rules.json"), encoding="utf-8"))
for r in rules:
    for line in r.get("lines", []):
        if "%s" not in line:
            texts.add(line.strip())

man = {}
for ch in ("seele", "seele_black", "elysia"):
    m = json.load(io.open(os.path.join(base, rf"android\app\src\main\assets\voice\{ch}\manifest.json"), encoding="utf-8"))
    man[ch] = {x["text"].strip() for x in m["lines"]}

norm = lambda s: re.sub(r'[\s，。！？、；：,.!?;:~～…—"“”‘’（）()]', '', s)
texts = sorted(t for t in texts if t and "%s" not in t and not t.startswith("http") and t not in ("", " "))
print("texts", len(texts), "speak_calls", speak_calls)
for ch in man:
    miss = [t for t in texts if t not in man[ch]]
    print(ch, "manifest", len(man[ch]), "missing", len(miss))
os.makedirs(os.path.join(base, "tmp_tts"), exist_ok=True)
io.open(os.path.join(base, "tmp_tts", "texts.json"), "w", encoding="utf-8").write(json.dumps(texts, ensure_ascii=False, indent=1))
for i, t in enumerate(texts[:40]):
    print(i, t)
