# -*- coding: utf-8 -*-
"""最小的 TTS 桥：GET /tts?text=... 用 Windows SAPI 合成中文语音，返回 16k/16bit/单声道 WAV。

用法：python -X utf8 tools/tts_server.py [端口]
手表侧：串口 H 192.168.137.1:8090 之后，BLE 下发 {"t":"tts","text":"..."} 即可播放。
"""
import io
import os
import subprocess
import sys
import tempfile
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import audioop

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
PS = [
    "powershell", "-NoProfile", "-Command",
    "Add-Type -AssemblyName System.Speech; "
    "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
    "$s.SelectVoice('Microsoft Huihui Desktop'); "
    "$s.Rate = 0; $s.SetOutputToWaveFile('{out}'); $s.Speak('{text}'); $s.Dispose()",
]


def synth(text: str) -> bytes:
    tmp = os.path.join(tempfile.gettempdir(), "seele_tts.wav")
    if os.path.exists(tmp):
        os.remove(tmp)
    safe = text.replace("'", "''")
    cmd = [c.replace("{out}", tmp.replace("\\", "/")).replace("{text}", safe) for c in PS]
    subprocess.run(cmd, check=True, capture_output=True)
    with wave.open(tmp, "rb") as w:
        ch, sw, sr, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.readframes(w.getnframes())
    if ch == 2:
        frames = audioop.tomono(frames, sw, 0.5, 0.5)
    if sr != 16000:
        frames, _ = audioop.ratecv(frames, sw, 1, sr, 16000, None)
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(frames)
    return out.getvalue()


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/tts":
            text = parse_qs(u.query).get("text", [""])[0]
            if not text:
                self.send_error(400, "no text")
                return
            try:
                data = synth(text)
            except Exception as e:  # noqa: BLE001
                self.send_error(500, str(e))
                return
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            print("[tts] %s -> %d bytes" % (text[:20], len(data)), flush=True)
        elif u.path == "/events":
            body = b'{"ok":true,"events":[],"seq":0}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("TTS bridge on http://0.0.0.0:%d/tts?text=..." % PORT, flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
