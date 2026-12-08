import re, json, io, os, sys, subprocess, asyncio, edge_tts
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
voices = {
    "seele": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"),
    "seele_black": ("zh-CN-XiaoxiaoNeural", "-4%", "-6Hz"),
    "elysia": ("zh-CN-XiaoyiNeural", "+2%", "+10Hz"),
}
copy_src = {"seele_black": "seele"}

log = io.open(os.path.join(base, r"tmp_tts\gen.log"), "w", encoding="utf-8")
def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True); log.write(line + "\n"); log.flush()

def synth(text, voice, rate, pitch, out_mp3):
    async def run():
        c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await c.save(out_mp3)
    asyncio.run(run())

report = {}
for ch in ("seele", "elysia", "seele_black"):
    mpath = os.path.join(assets, ch, "manifest.json")
    m = json.load(io.open(mpath, encoding="utf-8"))
    have = {x["text"].strip() for x in m["lines"]}
    if ch in copy_src:
        src = copy_src[ch]
        srcm = json.load(io.open(os.path.join(assets, src, "manifest.json"), encoding="utf-8"))
        src_by_text = {x["text"].strip(): x for x in srcm["lines"]}
        added = 0
        for t in sorted(pools["seele"] - have):
            s = src_by_text.get(t)
            if not s: continue
            dst = os.path.join(assets, ch, s["file"])
            if not os.path.exists(dst):
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(assets, src, s["file"]), "-c", "copy", dst], check=True)
            m["lines"].append({**s, "character": ch})
            added += 1
        json.dump(m, io.open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        report[ch] = added; say(ch, "copied", added)
        continue
    pool = pools[ch]
    miss = sorted(pool - have)
    voice, rate, pitch = voices[ch]
    added = 0; n = len(miss)
    for idx, t in enumerate(miss, 1):
        lid = "gen_%03d" % (len(m["lines"]) + 1)
        fname = lid + ".ogg"
        mp3 = os.path.join(base, r"tmp_tts", ch + "_" + lid + ".mp3")
        ogg = os.path.join(assets, ch, fname)
        try:
            synth(t, voice, rate, pitch, mp3)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
            dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip()
            m["lines"].append({"id": lid, "character": ch, "category": "fixed", "trigger": "fixed", "text": t,
                               "file": fname, "duration_ms": int(float(dur) * 1000), "priority": 40,
                               "cooldown_min": 0, "repeatable": True, "mood": "SPEAK"})
            added += 1
            say(f"[{ch}] {idx}/{n} {lid} {t}")
        except Exception as e:
            say(f"[{ch}] FAIL {t}: {e}")
    json.dump(m, io.open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    report[ch] = added; say(ch, "generated", added, "/", n)

json.dump(report, io.open(os.path.join(base, r"tmp_tts\gen_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
say("DONE", report)
