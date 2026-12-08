import json, io, os, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
assets = os.path.join(base, r"android\app\src\main\assets\voice")
tmp = os.path.join(base, "tmp_tts")

def conv(ch, idx, file):
    mp3 = os.path.join(tmp, f"full_{ch}_{idx:03d}.mp3")
    ogg = os.path.join(assets, ch, file)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "5", ogg], check=True)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip()
    return int(float(dur) * 1000)

for ch in ("elysia",):
    mpath = os.path.join(assets, ch, "manifest.json")
    m = json.load(io.open(mpath, encoding="utf-8"))
    # ensure texts still original order
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(conv, ch, i, x["file"]) for i, x in enumerate(m["lines"])]
        for x, f in zip(m["lines"], futs):
            x["duration_ms"] = f.result()
    json.dump(m, io.open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("elysia done", len(m["lines"]))

# seele_black 复制 seele
sm = json.load(io.open(os.path.join(assets, "seele", "manifest.json"), encoding="utf-8"))
b = json.load(io.open(os.path.join(assets, "seele_black", "manifest.json"), encoding="utf-8"))
for x in sm["lines"]:
    shutil.copyfile(os.path.join(assets, "seele", x["file"]), os.path.join(assets, "seele_black", x["file"]))
b["lines"] = [{**x, "character": "seele_black"} for x in sm["lines"]]
json.dump(b, io.open(os.path.join(assets, "seele_black", "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("black done", len(b["lines"]))
