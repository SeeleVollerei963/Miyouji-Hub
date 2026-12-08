import json, io, os, subprocess, asyncio, edge_tts
base = r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest"
assets = os.path.join(base, r"android\app\src\main\assets\voice")
quotes = {
    "seele": [
        "「布洛妮娅姐姐说，你会来。」",
        "「别怕，我会一直在你身边。」",
        "「等这一切结束，一起去看海吧。」",
        "「今天……可以只属于我吗？」",
        "「还没睡吗？那就再陪我一会儿。」",
    ],
    "seele_black": [
        "「布洛妮娅姐姐说，你会来。」",
        "「别怕，我会一直在你身边。」",
        "「等这一切结束，一起去看海吧。」",
        "「今天……可以只属于我吗？」",
        "「还没睡吗？那就再陪我一会儿。」",
    ],
    "elysia": [
        "「第一次见面，我就觉得你很特别。」",
        "「别怕，粉色妖精小姐会一直陪着你。」",
        "「等一切结束，一起去看星星吧？」",
        "「今天……可以只属于我吗？」",
        "「还没睡吗？那就再陪我一会儿。」",
    ],
}
voices = {"seele": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"),
          "seele_black": ("zh-CN-XiaoxiaoNeural", "-4%", "-6Hz"),
          "elysia": ("zh-CN-XiaoyiNeural", "+2%", "+10Hz")}

async def synth(t, v, r, p, out):
    await edge_tts.Communicate(t, v, rate=r, pitch=p).save(out)

for ch, qs in quotes.items():
    voice, rate, pitch = voices[ch]
    for i, q in enumerate(qs, 1):
        mp3 = os.path.join(base, "tmp_tts", f"{ch}_quote_{i}.mp3")
        asyncio.run(synth(q, voice, rate, pitch, mp3))
        ogg = os.path.join(assets, ch, f"quote_{i:02d}.ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", ogg], capture_output=True, text=True).stdout.strip())
        mpath = os.path.join(assets, ch, "manifest.json")
        m = json.load(io.open(mpath, encoding="utf-8"))
        lid = f"quote_{i:02d}"
        m["lines"] = [x for x in m["lines"] if x["id"] != lid]
        m["lines"].append({"id": lid, "character": ch, "category": "theater", "trigger": "theater", "text": q,
                           "file": lid + ".ogg", "duration_ms": int(dur * 1000), "priority": 90,
                           "cooldown_min": 0, "repeatable": True, "mood": "SPEAK"})
        json.dump(m, io.open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("ADD", ch, lid, q, flush=True)
print("DONE")
