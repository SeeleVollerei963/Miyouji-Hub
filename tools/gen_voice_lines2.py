import re, json, io, os, subprocess, asyncio, edge_tts
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
assets = os.path.join(base, r"android\app\src\main\assets\voice")
kt = io.open(os.path.join(base, r"android\app\src\main\java\com\seele\agest\MainActivity.kt"), encoding="utf-8").read()
def blk(m):
    i = kt.find(m); j = kt.find("\n    )", i); return kt[i:j]
pet = set(re.findall(r'"([^"\n]{2,80})"', blk("private val petLines = listOf(")))
ely = set(re.findall(r'"([^"\n]{2,80})"', blk("private val elysiaPetLines = listOf(")))
i = kt.find("val lines = when (voicePackCharacter())"); tail = kt[i:i+800]
e_pro = set(re.findall(r'"([^"\n]{2,80})"', tail.split("else ->")[0]))
s_pro = set(re.findall(r'"([^"\n]{2,80})"', tail.split("else ->")[1].split("}")[0]))
spoken = set(m.group(1) for m in re.finditer(r'[Ss]peak\w*\s*\(\s*(?:this\s*,\s*)?"([^"\n]{2,80})"', kt))
neutral = spoken - pet - ely - e_pro - s_pro
rules = json.load(io.open(os.path.join(assets, "rules.json"), encoding="utf-8"))
rule = set(l for r in rules for l in r.get("lines", []) if "%s" not in l)
tok = {"HAPPY", "SPEAK", "THINK", "WAVE"}
clean = lambda S: {x.strip() for x in S if x.strip() and x.strip() not in tok}
pools = {"seele": clean(pet | s_pro | rule | neutral), "elysia": clean(ely | e_pro | rule | neutral)}
voices = {"seele": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"), "elysia": ("zh-CN-XiaoyiNeural", "+2%", "+10Hz")}

def covered(m, t): return any(x["text"].strip() == t for x in m["lines"])
def gen_id(m):
    n = 301
    ids = {x["id"] for x in m["lines"]}
    while f"gen_{n:03d}" in ids: n += 1
    return f"gen_{n:03d}"

jobs = []
for ch in ("seele", "elysia"):
    mpath = os.path.join(assets, ch, "manifest.json")
    m = json.load(io.open(mpath, encoding="utf-8"))
    for t in sorted(pools[ch]):
        if covered(m, t): continue
        jobs.append((ch, t))
print("jobs", len(jobs), flush=True)

sem = asyncio.Semaphore(6)
async def one(ch, t):
    lid = gen_id_map[ch][t]
    mp3 = os.path.join(base, r"tmp_tts", f"{ch}_{lid}.mp3")
    voice, rate, pitch = voices[ch]
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(t, voice, rate=rate, pitch=pitch).save(mp3)
                break
            except Exception as e:
                if attempt == 2: raise
                await asyncio.sleep(1.5)
    return ch, t, lid, mp3

# assign ids up-front per char
gen_id_map = {}
for ch in ("seele", "elysia", "seele_black"):
    m = json.load(io.open(os.path.join(assets, ch, "manifest.json"), encoding="utf-8"))
    gen_id_map[ch] = {}
    n = 301
    ids = {x["id"] for x in m["lines"]}
    for _, t in [j for j in jobs if j[0] == ch]:
        while f"gen_{n:03d}" in ids: n += 1
        gen_id_map[ch][t] = f"gen_{n:03d}"; ids.add(f"gen_{n:03d}")

async def main():
    return await asyncio.gather(*[one(ch, t) for ch, t in jobs])

results = asyncio.run(main())
added = {"seele": 0, "elysia": 0}
for ch, t, lid, mp3 in sorted(results, key=lambda r: (r[0], r[2])):
    ogg = os.path.join(assets, ch, lid + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip()
    mpath = os.path.join(assets, ch, "manifest.json")
    m = json.load(io.open(mpath, encoding="utf-8"))
    m["lines"].append({"id": lid, "character": ch, "category": "fixed", "trigger": "fixed", "text": t,
                       "file": lid + ".ogg", "duration_ms": int(float(dur) * 1000), "priority": 40,
                       "cooldown_min": 0, "repeatable": True, "mood": "SPEAK"})
    json.dump(m, io.open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    added[ch] += 1
    print("ADD", ch, lid, t, flush=True)

# seele_black：复制 seele 新增条目与文件
m = json.load(io.open(os.path.join(assets, "seele_black", "manifest.json"), encoding="utf-8"))
sm = json.load(io.open(os.path.join(assets, "seele", "manifest.json"), encoding="utf-8"))
have = {x["text"].strip() for x in m["lines"]}
cnt = 0
for x in sm["lines"]:
    if x["id"].startswith("gen_") and x["text"].strip() not in have:
        dst = os.path.join(assets, "seele_black", x["file"])
        if not os.path.exists(dst):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(assets, "seele", x["file"]), "-c", "copy", dst], check=True)
        m["lines"].append({**x, "character": "seele_black"}); cnt += 1
json.dump(m, io.open(os.path.join(assets, "seele_black", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("DONE", added, "black+", cnt)
