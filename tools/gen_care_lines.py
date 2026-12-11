# -*- coding: utf-8 -*-
"""为动态系统句补齐离线角色语音（edge-tts -> ogg 24k mono），并追加 manifest。"""
import asyncio, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest")
VOICE = ROOT / "android/app/src/main/assets/voice"
CHARS = ["seele", "elysia", "seele_black"]
VOICE_CFG = {
    "seele": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"),
    "elysia": ("zh-CN-XiaoyiNeural", "+2%", "+10Hz"),
    "seele_black": ("zh-CN-XiaoxiaoNeural", "-4%", "-2Hz"),
}
NEW_LINES = [
    ("外面有点冷，记得添件外套。", "care"),
    ("下雪啦，出门注意路滑，穿暖一点。", "care"),
    ("今天有雨，出门记得带伞。", "care"),
]

PUNCT = r'[\s，。！？、；：,.!?;:~～…"\'“”‘’（）()「」『』《》【】〔〕—－·♪]'
def norm(s): return re.sub(PUNCT, "", s)

async def synth(text, voice, rate, pitch, out_mp3):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await c.save(str(out_mp3))

def to_ogg(mp3: Path, ogg: Path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3),
                    "-ac", "1", "-ar", "24000", "-c:a", "libvorbis", "-q:a", "4", str(ogg)], check=True)

def dur_ms(ogg: Path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(ogg)], capture_output=True, text=True, check=True)
    return int(float(out.stdout.strip()) * 1000)

def main():
    made = []
    for ch in CHARS:
        mp = VOICE / ch / "manifest.json"
        data = json.loads(mp.read_text(encoding="utf-8"))
        have = {norm(x["text"]) for x in data["lines"]}
        used = {x.get("id") for x in data["lines"]}
        for text, cat in NEW_LINES:
            if norm(text) in have:
                continue
            n = 400
            while f"gen_{n}" in used:
                n += 1
            vid = f"gen_{n}"
            async def run():
                with tempfile.TemporaryDirectory() as td:
                    mp3 = Path(td) / "a.mp3"; ogg = VOICE / ch / f"{vid}.ogg"
                    voice, rate, pitch = VOICE_CFG[ch]
                    await synth(text, voice, rate, pitch, mp3)
                    to_ogg(mp3, ogg)
                    return dur_ms(ogg)
            d = asyncio.run(run())
            data["lines"].append({
                "id": vid, "character": ch, "category": "fixed", "trigger": "care",
                "text": text, "file": f"{vid}.ogg", "duration_ms": d,
                "priority": 60, "cooldown_min": 0, "repeatable": True, "mood": "SPEAK",
            })
            used.add(vid); have.add(norm(text))
            made.append((ch, vid, text, d))
            print("gen", ch, vid, d, text)
        mp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("done", len(made))

if __name__ == "__main__":
    main()
