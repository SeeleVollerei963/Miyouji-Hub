import re, json, io, os
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
kt = io.open(os.path.join(base, r"android\app\src\main\java\com\seele\agest\MainActivity.kt"), encoding="utf-8").read()

def block_after(marker, start=0):
    i = kt.find(marker, start)
    if i < 0: return ""
    j = kt.find("\n    )", i)
    return kt[i:j]

pet = set(re.findall(r'"([^"\n]{2,80})"', block_after("private val petLines = listOf(")))
ely = set(re.findall(r'"([^"\n]{2,80})"', block_after("private val elysiaPetLines = listOf(")))

# rules
rules = json.load(io.open(os.path.join(base, r"android\app\src\main\assets\voice\rules.json"), encoding="utf-8"))
rule_lines = set(l.strip() for r in rules for l in r.get("lines", []) if "%s" not in l)

man = {}
for ch in ("seele", "seele_black", "elysia"):
    m = json.load(io.open(os.path.join(base, rf"android\app\src\main\assets\voice\{ch}\manifest.json"), encoding="utf-8"))
    man[ch] = m

def have(ch, t):
    return any(x["text"].strip() == t for x in man[ch]["lines"])

# proactive blocks (per char)
i = kt.find("val lines = when (voicePackCharacter())")
tail = kt[i:i+700]
e_pro = set(re.findall(r'"([^"\n]{2,80})"', tail.split('else ->')[0]))
s_pro = set(re.findall(r'"([^"\n]{2,80})"', tail.split('else ->')[1].split('}')[0]))

shared_candidates = set(re.findall(r'"([^"\n]{2,80})"', kt))
# only texts actually passed to speak-ish calls
spoken = set()
for m in re.finditer(r'[Ss]peak\w*\s*\(\s*(?:this\s*,\s*)?"([^"\n]{2,80})"', kt):
    spoken.add(m.group(1))
for m in re.finditer(r'playText\s*\([^)]{0,200}?"([^"\n]{2,80})"', kt):
    spoken.add(m.group(1))
for m in re.finditer(r'action\("([^"\n]{2,80})"\)\s*\{\s*speak\(', kt):
    spoken.add(m.group(1))

tok = {"HAPPY","SPEAK","THINK","WAVE","SAD","IDLE","seele-system","seele","elysia"}
def clean(ss): return {t.strip() for t in ss if t.strip() and t.strip() not in tok and "%s" not in t}

pools = {
  "seele": clean(pet | s_pro | rule_lines | spoken),
  "seele_black": clean(pet | s_pro | rule_lines | spoken),
  "elysia": clean(ely | e_pro | rule_lines | spoken),
}
out = {}
for ch, pool in pools.items():
    miss = sorted(t for t in pool if not have(ch, t))
    # skip elysia-only flavored lines in seele pools and vice versa by cross-manifest presence
    other = "elysia" if ch != "elysia" else "seele"
    miss = [t for t in miss if not (ch != "elysia" and have("elysia", t) and not have("seele", t))]
    out[ch] = miss
    print(ch, "pool", len(pool), "missing", len(miss))
allm = set().union(*out.values())
print("total unique missing", len(allm))
io.open(os.path.join(base, r"tmp_tts\missing.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
for t in sorted(allm)[:30]:
    print("-", t)
