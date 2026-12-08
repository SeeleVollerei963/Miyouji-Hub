import json, io, os, subprocess, asyncio, edge_tts, shutil
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
assets = os.path.join(base, r"android\app\src\main\assets\voice")
tmp = os.path.join(base, "tmp_tts")
os.makedirs(tmp, exist_ok=True)
log = io.open(os.path.join(tmp, "fullpack.log"), "w", encoding="utf-8")
def say(*a):
    line = " ".join(str(x) for x in a); print(line, flush=True); log.write(line + "\n"); log.flush()

voices = {"seele": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"), "elysia": ("zh-CN-XiaoyiNeural", "+2%", "+10Hz")}
texts = {}
meta = {}
for ch in ("seele", "elysia"):
    m = json.load(io.open(os.path.join(assets, ch, "manifest.json"), encoding="utf-8"))
    texts[ch] = [x["text"] for x in m["lines"]]
    meta[ch] = m["lines"]
    say(ch, "entries", len(texts[ch]))

sem = asyncio.Semaphore(10)
async def one(ch, idx, text):
    voice, rate, pitch = voices[ch]
    out = os.path.join(tmp, f"full_{ch}_{idx:03d}.mp3")
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)
                if os.path.getsize(out) > 1500:
                    return
            except Exception as e:
                if attempt == 3:
                    say("FAIL", ch, idx, text, e); return
            await asyncio.sleep(1.0 + attempt)
    say("SMALL", ch, idx, text)

async def main():
    tasks = []
    for ch in ("seele", "elysia"):
        for i, t in enumerate(texts[ch]):
            tasks.append(one(ch, i, t))
    await asyncio.gather(*tasks)

asyncio.run(main())
say("synth done, converting")

def rebuild(ch, ids_prefix_from=None):
    mpath = os.path.join(assets, ch, "manifest.json")
    old = json.load(io.open(mpath, encoding="utf-8"))
    entries = []
    for i, x in enumerate(old["lines"]):
        src = os.path.join(tmp, f"full_{ch if ch != 'seele_black' else 'seele'}_{i:03d}.mp3")
        ogg = os.path.join(assets, ch, x["file"])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip())
        e = dict(x); e["duration_ms"] = int(dur * 1000)
        entries.append(e)
    return entries

new_seele = rebuild("seele")
json.dump({"version": 2, "character": "seele", "lines": new_seele}, io.open(os.path.join(assets, "seele", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
new_ely = rebuild("elysia")
json.dump({"version": 2, "character": "elysia", "lines": new_ely}, io.open(os.path.join(assets, "elysia", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# seele_black: 复制 seele 音频与条目
old_black = json.load(io.open(os.path.join(assets, "seele_black", "manifest.json"), encoding="utf-8"))
black_by_old = {x["id"]: x for x in old_black["lines"]}
bentries = []
for i, e in enumerate(new_seele):
    src = os.path.join(assets, "seele", e["file"]); dst = os.path.join(assets, "seele_black", e["file"])
    shutil.copyfile(src, dst)
    b = dict(e); b["character"] = "seele_black"; bentries.append(b)
json.dump({"version": 2, "character": "seele_black", "lines": bentries}, io.open(os.path.join(assets, "seele_black", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
say("DONE seele", len(new_seele), "elysia", len(new_ely), "black", len(bentries))
