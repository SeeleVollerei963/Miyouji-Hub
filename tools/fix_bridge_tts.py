import io, re
p = r"p0/bridge/server.py"
s = io.open(p, encoding="utf-8").read()
start = s.index("def sapi_tts(")
end = s.index("def proxy_tts(text: str)")
new = '''def sapi_tts(text: str) -> tuple[bytes, str]:
    """用 Windows SAPI 离线合成 16k/16bit 单声道 WAV（手表 GET /tts?text=）。"""
    import audioop
    import subprocess
    import tempfile

    text = (text or "").strip()
    if not text:
        raise ValueError("empty text")
    tmp = os.path.join(tempfile.gettempdir(), "seele_tts_bridge.wav")
    if os.path.exists(tmp):
        os.remove(tmp)
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "try { $s.SelectVoice('Microsoft Huihui Desktop') } catch {}; "
        "$s.Rate = 0; $s.SetOutputToWaveFile('" + tmp.replace("\\\\", "/") + "'); "
        "$s.Speak('" + text.replace("'", "''") + "'); $s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, capture_output=True)
    with wave.open(tmp, "rb") as w:
        ch, sw, sr, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.readframes(w.getnframes())
    if ch == 2:
        frames = audioop.tomono(frames, sw, 0.5, 0.5)
    if sw != 2:
        frames = audioop.lin2lin(frames, sw, 2)
        sw = 2
    if sr != 16000:
        frames, _ = audioop.ratecv(frames, sw, 1, sr, 16000, None)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(frames)
    try:
        os.remove(tmp)
    except OSError:
        pass
    return out.getvalue(), "audio/wav"


'''
s = s[:start] + new + s[end:]
if "import wave" not in s:
    s = s.replace("import urllib.request", "import urllib.parse\nimport urllib.request\nimport wave", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("sapi_tts rewritten")
