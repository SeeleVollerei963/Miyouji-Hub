# -*- coding: utf-8 -*-
"""
Seele Agest · P0 BetterGI Webhook Bridge
零依赖（Python 3.9+ 标准库），用于第一步验证：
BetterGI Webhook -> PC 桥 -> 手机浏览器/后续 Android App。

启动：
    python server.py
默认：
    http://0.0.0.0:8088/?token=seele-p0
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
import wave
from collections import deque
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from uuid import uuid4

try:
    from PIL import Image, ImageStat
except Exception:  # Pillow 是可选的，没有也能跑
    Image = None
    ImageStat = None

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
DATA = Path(os.environ.get("P0_DATA_DIR", ROOT / "data")).resolve()
SHOTS = DATA / "screenshots"
EVENTS_FILE = DATA / "events.jsonl"
TOKEN = os.environ.get("P0_TOKEN", "seele-p0-9x7k2m")
PORT = int(os.environ.get("P0_PORT", "8088"))
MAX_BODY = 12 * 1024 * 1024  # 12 MB
MAX_SHOT = 6 * 1024 * 1024
TTS_URL = os.environ.get("P0_TTS_URL", "http://127.0.0.1:9880/") 
TTS_PROTOCOL = os.environ.get("P0_TTS_PROTOCOL", "legacy")
TTS_REF = os.environ.get(
    "P0_TTS_REF",
    r"C:\Users\y2463\Documents\deepseek-harness\default-workspace\seele-agest\voice\refs\seele_ref_01.wav",
)
TTS_PROMPT = os.environ.get(
    "P0_TTS_PROMPT",
    "希儿用声音将祝福传达给了舰长，希望舰长在新的一年能够达成自己所有的心愿",
)
ASR_URL = os.environ.get("P0_ASR_URL", "http://127.0.0.1:9881/asr")

DATA.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


_WEATHER_CODE = {
    0: "晴", 1: "晴", 2: "多云", 3: "阴",
    45: "雾", 48: "雾",
    51: "雨", 53: "雨", 55: "雨", 56: "雨", 57: "雨",
    61: "小雨", 63: "中雨", 65: "大雨", 66: "冻雨", 67: "冻雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪",
    80: "阵雨", 81: "阵雨", 82: "强阵雨",
    85: "阵雪", 86: "阵雪",
    95: "雷雨", 96: "雷雨", 99: "雷雨",
}

_WEATHER_CACHE: dict = {"at": 0.0, "data": None}


def weather_now() -> dict:
    """wttr.in current weather for Lanzhou, cached 10 minutes."""
    now = time.time()
    if _WEATHER_CACHE["data"] and now - _WEATHER_CACHE["at"] < 600:
        return _WEATHER_CACHE["data"]
    url = "https://wttr.in/Lanzhou?format=j1&lang=zh"
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    cur = (raw.get("current_condition") or [{}])[0]
    temp = int(cur.get("temp_C") or 0)
    desc = ""
    try:
        desc = (cur.get("lang_zh") or cur.get("weatherDesc") or [{}])[0].get("value", "")
    except Exception:
        desc = ""
    if not desc:
        desc = (cur.get("weatherDesc") or [{}])[0].get("value", "")
    data = {
        "city": "兰州",
        "temp": temp,
        "text": _zh_condition(desc),
        "raw": desc,
        "humidity": cur.get("humidity"),
        "wind": cur.get("windspeedKmph"),
        "at": now_iso(),
    }
    _WEATHER_CACHE.update({"at": now, "data": data})
    return data


def _zh_condition(desc: str) -> str:
    d = (desc or "").lower()
    if not d:
        return "未知"
    if "thunder" in d:
        return "雷雨"
    if "snow" in d or "blizzard" in d or "sleet" in d:
        return "雪" if "heavy" not in d else "大雪"
    if "rain" in d or "drizzle" in d:
        if "heavy" in d:
            return "大雨"
        if "moderate" in d:
            return "中雨"
        if "light" in d or "patchy" in d:
            return "小雨"
        return "雨"
    if "haze" in d or "smoke" in d or "smog" in d:
        return "霾"
    if "fog" in d or "mist" in d:
        return "雾"
    if "overcast" in d:
        return "阴"
    if "cloud" in d:
        return "多云"
    if "sun" in d or "clear" in d:
        return "晴"
    return desc[:4]


class Store:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._events: deque[dict] = deque(maxlen=300)
        self._recent: deque[tuple[float, tuple, dict]] = deque(maxlen=200)
        self._next_id = 1
        self._load_recent()

    def _load_recent(self) -> None:
        if not EVENTS_FILE.exists():
            return
        try:
            lines = EVENTS_FILE.read_text(encoding="utf-8").splitlines()[-50:]
            for line in lines:
                obj = json.loads(line)
                ev = {
                    "id": self._next_id,
                    "received_at": str(obj.get("received_at") or ""),
                    "event": str(obj.get("event") or "unknown"),
                    "result": str(obj.get("result") or ""),
                    "message": str(obj.get("message") or ""),
                    "timestamp": str(obj.get("timestamp") or ""),
                    "send_to": str(obj.get("send_to") or ""),
                    "screenshot_url": str(obj.get("screenshot_url") or ""),
                    "screenshot_quality": str(obj.get("screenshot_quality") or "unknown"),
                    "priority": str(obj.get("priority") or "normal"),
                    "data_keys": obj.get("data_keys") or [],
                    "raw_keys": obj.get("raw_keys") or [],
                }
                self._events.append(ev)
                self._next_id += 1
        except Exception:
            pass

    def find_duplicate(self, payload: dict) -> dict | None:
        fp = (
            str(payload.get("event") or ""),
            str(payload.get("timestamp") or ""),
            str(payload.get("message") or ""),
        )
        now = time.time()
        with self._lock:
            for ts, old_fp, ev in reversed(self._recent):
                if now - ts > 10:
                    break
                if old_fp == fp:
                    return ev
        return None

    def add(self, payload: dict) -> dict:
        with self._lock:
            eid = self._next_id
            self._next_id += 1
            event = str(payload.get("event") or "unknown")
            if event in ("task.error", "task.cancel", "js.error"):
                priority = "high"
            elif event in ("domain.reward", "domain.end", "dragon.end", "group.end", "daily.reward"):
                priority = "normal"
            else:
                priority = "low"
            ev = {
                "id": eid,
                "received_at": now_iso(),
                "event": event,
                "result": str(payload.get("result") or ""),
                "message": str(payload.get("message") or payload.get("event") or ""),
                "timestamp": str(payload.get("timestamp") or ""),
                "send_to": str(payload.get("send_to") or ""),
                "screenshot_url": payload.get("screenshot_url") or "",
                "screenshot_quality": payload.get("screenshot_quality") or "none",
                "priority": priority,
                "data_keys": payload.get("data_keys") or [],
                "raw_keys": sorted([k for k in payload.keys() if k not in ("screenshot", "screenshot_url", "data_keys", "screenshot_quality")]),
            }
            self._events.append(ev)
            fp = (ev["event"], ev["timestamp"], ev["message"])
            self._recent.append((time.time(), fp, ev))
            with EVENTS_FILE.open("a", encoding="utf-8") as f:
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
            return ev

    def since(self, since_id: int) -> list[dict]:
        with self._lock:
            if since_id <= 0:
                return list(self._events)[-50:]
            return [e for e in self._events if e["id"] > since_id]

    def count(self) -> int:
        with self._lock:
            return len(self._events)


STORE = Store()


def sapi_tts(text: str) -> tuple[bytes, str]:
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
        "$s.Rate = 0; $s.SetOutputToWaveFile('" + tmp.replace("\\", "/") + "'); "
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


def proxy_tts(text: str) -> tuple[bytes, str]:
    if TTS_PROTOCOL == "v2":
        # GPT-SoVITS api_v2.py: ref paths are on the remote training host.
        url = TTS_URL if TTS_URL.rstrip("/").endswith("/tts") else TTS_URL.rstrip("/") + "/tts"
        body = {
            "text": text,
            "text_lang": "zh",
            "ref_audio_path": TTS_REF,
            "prompt_text": TTS_PROMPT,
            "prompt_lang": "zh",
            "text_split_method": "cut5",
            "batch_size": 1,
            "media_type": "wav",
            "streaming_mode": False,
        }
    else:
        if not os.path.exists(TTS_REF):
            raise FileNotFoundError(f"TTS reference not found: {TTS_REF}")
        url = TTS_URL
        body = {
            "refer_wav_path": TTS_REF,
            "prompt_text": TTS_PROMPT,
            "prompt_language": "zh",
            "text": text,
            "text_language": "zh",
            "cut_punc": "，。？！",
        }
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read(), r.headers.get_content_type() or "audio/wav"


def proxy_asr(wav_bytes: bytes) -> dict:
    req = urllib.request.Request(
        ASR_URL,
        data=wav_bytes,
        headers={"Content-Type": "audio/wav"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode("utf-8"))


def prepare_payload(payload: dict) -> dict:
    """把 BetterGI 的 data 字段里可能有用的信息提到顶层，便于统一处理。"""
    data = payload.get("data")
    if isinstance(data, dict):
        payload["data_keys"] = sorted([str(k) for k in data.keys()])[:30]
        if not payload.get("screenshot"):
            for key in ("screenshot", "image", "img", "screen", "capture"):
                v = data.get(key)
                if isinstance(v, str) and len(v) > 100:
                    payload["screenshot"] = v
                    break
        if not payload.get("message"):
            for key in ("message", "text", "title"):
                v = data.get(key)
                if isinstance(v, str) and v.strip():
                    payload["message"] = v.strip()
                    break
    elif data is not None:
        payload["data_keys"] = [type(data).__name__]
    return payload


def save_screenshot(raw: str, event: str) -> tuple[str, str]:
    if not raw or len(raw) < 100:
        return "", "none"
    if len(raw) > MAX_SHOT * 2:
        return "", "too_large"
    ext = "jpg"
    data = raw
    if raw.startswith("data:image/"):
        head, _, b64 = raw.partition(",")
        data = b64
        m = re.search(r"data:image/([a-zA-Z0-9.+-]+)", head)
        if m:
            ext = m.group(1).lower().replace("jpeg", "jpg")
    try:
        blob = base64.b64decode(data, validate=False)
    except Exception:
        return "", "decode_error"
    if not blob or len(blob) > MAX_SHOT:
        return "", "too_large"
    if blob.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = "png"
    elif blob[:2] == b"\xff\xd8":
        ext = "jpg"
    elif blob[:4] == b"RIFF" and blob[8:12] == b"WEBP":
        ext = "webp"
    safe_event = re.sub(r"[^a-zA-Z0-9_.-]+", "_", event)[:40] or "event"
    name = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{safe_event}-{uuid4().hex[:6]}.{ext}"
    fp = SHOTS / name
    fp.write_bytes(blob)
    quality = "unknown"
    if Image is not None:
        try:
            img = Image.open(fp).convert("L")
            stat = ImageStat.Stat(img)
            mean = float(stat.mean[0])
            std = float(stat.stddev[0])
            if mean < 8 or mean > 247 or std < 3:
                quality = "blank"
            else:
                quality = "ok"
        except Exception:
            quality = "unknown"
    return f"/screenshots/{name}", quality


def json_response(handler: BaseHTTPRequestHandler, code: int, obj) -> None:
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def text_response(handler: BaseHTTPRequestHandler, code: int, body: bytes, ctype: str) -> None:
    handler.send_response(code)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def check_token(handler: BaseHTTPRequestHandler, query: dict) -> bool:
    supplied = ""
    if "token" in query and query["token"]:
        supplied = query["token"][0]
    if not supplied:
        supplied = handler.headers.get("X-Seele-Token", "")
    return bool(supplied) and supplied == TOKEN


class Handler(BaseHTTPRequestHandler):
    server_version = "SeeleP0/0.1"

    def log_message(self, fmt: str, *args) -> None:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {self.address_string()} {fmt % args}")

    def _query(self) -> dict:
        return parse_qs(urlparse(self.path).query, keep_blank_values=True)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Seele-Token")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        query = self._query()

        if path == "/" or path == "/index.html":
            html = (STATIC / "index.html").read_bytes()
            text_response(self, 200, html, "text/html; charset=utf-8")
            return

        if path == "/health":
            json_response(self, 200, {
                "ok": True,
                "service": "seele-p0-bridge",
                "time": now_iso(),
                "events": STORE.count(),
                "default_token": TOKEN == "seele-p0",
            })
            return

        if path == "/weather":
            if not check_token(self, query):
                json_response(self, 401, {"ok": False, "error": "bad token"})
                return
            try:
                json_response(self, 200, {"ok": True, **weather_now()})
            except Exception as exc:
                json_response(self, 200, {"ok": False, "error": str(exc)})
            return

        if path == "/tts":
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

        if path == "/events":
            if not check_token(self, query):
                json_response(self, 401, {"ok": False, "error": "bad token"})
                return
            try:
                since = int((query.get("since") or ["0"])[0])
            except ValueError:
                since = 0
            events = STORE.since(since)
            last = events[-1]["id"] if events else since
            import time as _t
            json_response(self, 200, {"ok": True, "events": events, "lastId": last,
                                      "now": int(_t.time())})
            return

        if path.startswith("/screenshots/"):
            name = Path(path).name
            fp = (SHOTS / name).resolve()
            if not str(fp).startswith(str(SHOTS.resolve())) or not fp.exists():
                json_response(self, 404, {"ok": False, "error": "not found"})
                return
            ctype = "image/png" if fp.suffix.lower() == ".png" else "image/jpeg"
            text_response(self, 200, fp.read_bytes(), ctype)
            return

        json_response(self, 404, {"ok": False, "error": "not found"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        query = self._query()

        if path not in ("/bettergi/webhook", "/mock", "/tts", "/asr"):
            json_response(self, 404, {"ok": False, "error": "not found"})
            return

        if not check_token(self, query):
            json_response(self, 401, {"ok": False, "error": "bad token"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            json_response(self, 413, {"ok": False, "error": "body too large or empty"})
            return

        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("not an object")
        except Exception as e:
            json_response(self, 400, {"ok": False, "error": f"bad json: {e}"})
            return

        event = str(payload.get("event") or "notify.test")
        if path == "/tts":
            text = str(payload.get("text") or "").strip()
            if not text:
                json_response(self, 400, {"ok": False, "error": "text is required"})
                return
            try:
                audio, ctype = proxy_tts(text)
                text_response(self, 200, audio, ctype)
            except Exception as e:
                json_response(self, 502, {"ok": False, "error": f"tts upstream failed: {e}"})
            return

        if path == "/asr":
            raw = str(payload.get("wav") or "")
            try:
                wav = base64.b64decode(raw)
            except Exception:
                wav = b""
            if len(wav) < 1000:
                json_response(self, 400, {"ok": False, "error": "wav is required"})
                return
            try:
                json_response(self, 200, proxy_asr(wav))
            except Exception as e:
                json_response(self, 502, {"ok": False, "error": f"asr upstream failed: {e}"})
            return

        payload = prepare_payload(payload)
        duplicate = STORE.find_duplicate(payload)
        if duplicate is not None:
            json_response(self, 200, {"ok": True, "duplicate": True, "id": duplicate["id"], "event": duplicate})
            return
        shot_url, shot_quality = save_screenshot(str(payload.get("screenshot") or ""), event)
        payload["screenshot_url"] = shot_url
        payload["screenshot_quality"] = shot_quality
        ev = STORE.add(payload)
        print(f"  event #{ev['id']} {ev['event']} {ev['message'][:60]}")
        json_response(self, 200, {"ok": True, "id": ev["id"], "event": ev, "screenshot_url": shot_url})


def main() -> None:
    print("=" * 64)
    print("Seele Agest · P0 BetterGI Webhook Bridge")
    print(f"  listen : http://0.0.0.0:{PORT}")
    print(f"  token  : {TOKEN}")
    print(f"  data   : {DATA}")
    if TOKEN == "seele-p0":
        print("  WARN   : 默认 token，请改 P0_TOKEN；只在内网使用。")
    print("  手机浏览器打开：http://<PC局域网IP>:%d/?token=%s" % (PORT, TOKEN))
    print("=" * 64)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
