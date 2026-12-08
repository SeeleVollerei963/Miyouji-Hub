#!/usr/bin/env python3
"""Local Piper TTS service for the Seele P0 bridge.

POST /  {"text": "..."}  -> audio/wav
GET  /health             -> {"ok": true}
"""
from __future__ import annotations

import io
import json
import os
import tempfile
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import traceback

from piper import PiperVoice, SynthesisConfig

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = Path(os.environ.get(
    "P0_TTS_MODEL_DIR",
    ROOT / "voice" / "seele_bh3" / "model",
))
MODEL = Path(os.environ.get("P0_TTS_MODEL", MODEL_DIR / "seele_final.onnx"))
CONFIG = Path(os.environ.get("P0_TTS_CONFIG", str(MODEL) + ".json"))
ESPEAK = Path(os.environ.get("P0_TTS_ESPEAK", MODEL_DIR / "espeak-ng-data"))
PORT = int(os.environ.get("P0_TTS_PORT", "9880"))

voice = None
lock = threading.Lock()
synth = SynthesisConfig(
    volume=1.0,
    length_scale=1.0,
    noise_scale=0.667,
    noise_w_scale=0.8,
    normalize_audio=True,
)


def ensure_voice():
    global voice
    if voice is not None:
        return voice
    if not MODEL.exists():
        raise FileNotFoundError(f"TTS model not installed: {MODEL}")
    voice = PiperVoice.load(MODEL, CONFIG, espeak_data_dir=ESPEAK)
    return voice


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"[tts] {self.address_string()} {fmt % args}")

    def _json(self, code: int, obj: dict):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/health"):
            if MODEL.exists():
                self._json(200, {"ok": True, "service": "seele-piper-tts", "model": str(MODEL)})
            else:
                self._json(503, {"ok": False, "service": "seele-piper-tts",
                                 "error": f"TTS model not installed: {MODEL}"})
        else:
            self._json(404, {"ok": False})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
            text = str(payload.get("text") or "").strip()
            if not text:
                self._json(400, {"ok": False, "error": "text is required"})
                return
            buf = io.BytesIO()
            with lock:
                v = ensure_voice()
                chunks = list(v.synthesize(text, syn_config=synth))
            if not chunks:
                raise RuntimeError(f"no audio chunks for text={text!r} model={MODEL}")
            first = chunks[0]
            rate = first.sample_rate
            pcm = b"".join(chunk.audio_int16_bytes for chunk in chunks)
            out_rate = 32000
            if rate != out_rate:
                import numpy as np
                x = np.frombuffer(pcm, dtype="<i2").astype(np.float32)
                n = int(len(x) * out_rate / rate)
                y = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
                pcm = np.clip(y, -32768, 32767).astype("<i2").tobytes()
                rate = out_rate
            with wave.open(buf, "wb") as wav:
                wav.setnchannels(first.sample_channels)
                wav.setsampwidth(first.sample_width)
                wav.setframerate(rate)
                wav.writeframes(pcm)
            audio = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(audio)))
            self.end_headers()
            self.wfile.write(audio)
        except Exception as e:
            self._json(500, {"ok": False, "error": traceback.format_exc()})


if __name__ == "__main__":
    print(f"Seele Piper TTS on 0.0.0.0:{PORT}")
    print(f"model: {MODEL}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
