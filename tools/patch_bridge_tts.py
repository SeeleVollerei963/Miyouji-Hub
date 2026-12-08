import io
p = r"p0/bridge/server.py"
s = io.open(p, encoding="utf-8").read()
if "def sapi_tts(" not in s:
    helper = '''

def sapi_tts(text: str) -> tuple[bytes, str]:
    """用 Windows SAPI 合成 16k/16bit 单声道 WAV（离线，手表端只需 GET /tts?text=）。"""
    import subprocess
    import tempfile
    import audioop

    text = (text or "").strip()
    if not text:
        raise ValueError("empty text")
    script = (
        "Add-Type -AssemblyName System.Speech;"
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        "try{$s.SelectVoice('Microsoft Huihui Desktop')}catch{};"
        "$s.Rate=0;"
        f"$s.SetOutputToWaveFile('{{out}}');$s.Speak({{text}});$s.Dispose()"
    )
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "t.wav"
        ps = script.format(out=str(out).replace("'", "''"), text="\\"" + text.replace('"', '`"') + "\\"")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, capture_output=True)
        data = out.read_bytes()
    with __import__("wave").open(io.BytesIO(data)) as w:
        raw, sw, _, nch = w.readframes(w.getnframes()), w.getsampwidth(), w.getframerate(), w.getnchannels()
    if nch > 1:
        raw = audioop.tomono(raw, sw, 0.5, 0.5)
    if sw != 2:
        raw = audioop.lin2lin(raw, sw, 2)
    if framerate_ := 16000:
        raw, _ = audioop.ratecv(raw, 2, 1, framerate_, 16000, None)
    buf = io.BytesIO()
    with __import__("wave").open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(raw)
    return buf.getvalue(), "audio/wav"

'''
    s = s.replace("\n\ndef proxy_tts(text: str)", helper + "\ndef proxy_tts(text: str)")

if 'path == "/tts":' not in s.split("def do_GET")[1].split("def do_POST")[0]:
    s = s.replace('''        if path == "/events":''',
                  '''        if path == "/tts":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            text = (qs.get("text") or [""])[0].strip()
            if not text:
                json_response(self, 400, {"ok": False, "error": "text is required"})
                return
            try:
                audio, ctype = sapi_tts(text)
                text_response(self, 200, audio, ctype)
            except Exception as e:
                json_response(self, 502, {"ok": False, "error": f"tts failed: {e}"})
            return

        if path == "/events":''', 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("bridge GET /tts added")
