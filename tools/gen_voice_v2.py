# -*- coding: utf-8 -*-
"""UI2.21: 更贴角色的声线全量重生成（希儿低软、黑希更低沉、爱莉更亮更甜）。"""
import json, io, os, asyncio, subprocess
import edge_tts
from concurrent.futures import ThreadPoolExecutor

BASE = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
ASSETS = os.path.join(BASE, r"android\app\src\main\assets\voice")
TMP = os.path.join(BASE, "tmp_tts_v2")
os.makedirs(TMP, exist_ok=True)
LOG = io.open(os.path.join(TMP, "gen.log"), "w", encoding="utf-8")

def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    LOG.write(line + "\n"); LOG.flush()

VOICES = {
    "seele":       ("zh-CN-XiaoxiaoNeural", "-12%", "-24Hz"),
    "seele_black": ("zh-CN-XiaoxiaoNeural", "-16%", "-45Hz"),
    "elysia":      ("zh-CN-XiaoyiNeural",    "+6%",  "+26Hz"),
}

manifests = {ch: json.load(io.open(os.path.join(ASSETS, ch, "manifest.json"), encoding="utf-8"))
             for ch in ("seele", "seele_black", "elysia")}

sem = asyncio.Semaphore(12)

async def synth(ch, idx, text):
    voice, rate, pitch = VOICES[ch]
    out = os.path.join(TMP, f"v2_{ch}_{idx:03d}.mp3")
    if os.path.exists(out) and os.path.getsize(out) > 1500:
        return
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)
                if os.path.getsize(out) > 1500:
                    return
            except Exception as e:
                if attempt == 3:
                    say("FAIL", ch, idx, text, repr(e)); return
            await asyncio.sleep(1.0 + attempt)
    say("SMALL", ch, idx, text)

async def main():
    tasks = []
    for ch in ("seele", "seele_black", "elysia"):
        for i, x in enumerate(manifests[ch]["lines"]):
            tasks.append(synth(ch, i, x["text"]))
    say("total synth", len(tasks))
    await asyncio.gather(*tasks)

asyncio.run(main())
say("synth done")

def conv_one(args):
    ch, i, file = args
    mp3 = os.path.join(TMP, f"v2_{ch}_{i:03d}.mp3")
    ogg = os.path.join(ASSETS, ch, file)
    if not os.path.exists(mp3):
        return None
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3,
                    "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "5", ogg], check=True)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip()
    return int(float(dur) * 1000)

for ch in ("seele", "seele_black", "elysia"):
    jobs = [(ch, i, x["file"]) for i, x in enumerate(manifests[ch]["lines"])]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for x, d in zip(manifests[ch]["lines"], ex.map(conv_one, jobs)):
            if d:
                x["duration_ms"] = d
    manifests[ch]["version"] = 4
    json.dump(manifests[ch], io.open(os.path.join(ASSETS, ch, "manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    say("done", ch, len(manifests[ch]["lines"]))
say("ALL DONE")
