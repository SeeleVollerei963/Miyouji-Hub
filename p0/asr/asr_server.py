"""
P0 ASR sidecar: fast Whisper on the PC.
Run with GPT-SoVITS runtime python:
  runtime\\python.exe asr_server.py --port 9881
"""
import argparse
import os
import tempfile

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel
import uvicorn

app = FastAPI(title="Seele ASR")
model = None

DEFAULT_PROMPT = (
    "以下是希儿和原神、星穹铁道玩家的中文对话。"
    "用户是甘肃天水人，口音带天水方言；常说：阿达(哪里)、制达(这里)、"
    "组啥(做什么)、咥(吃)、嫑(不要)、谝传(聊天)、尕(小)、攒劲(厉害)、"
    "么麻达(没问题)、夜来(昨天)、今个(今天)、明个(明天)。"
    "玩家常说：我主玩原神、我主玩星穹铁道、深渊、圣遗物、配队、"
    "命座、专武、树脂、委托、米游社。"
    "角色名：可莉、雷电将军、纳西妲、胡桃、甘雨、钟离、温迪、芙宁娜、"
    "那维莱特、希儿、布洛妮娅、流萤、黄泉、花火。"
    "圣遗物词条：暴击率、暴击伤害、攻击力、元素精通、充能效率、"
    "火伤杯、攻击沙、暴击头。"
)


@app.on_event("startup")
def load_model():
    global model
    name = os.environ.get("P0_ASR_MODEL", "base")
    device = os.environ.get("P0_ASR_DEVICE", "cpu")
    compute = os.environ.get(
        "P0_ASR_COMPUTE", "int8" if device == "cpu" else "float16"
    )
    model = WhisperModel(name, device=device, compute_type=compute)
    print(f"ASR model loaded: {name} device={device} compute={compute}", flush=True)


@app.get("/health")
def health():
    return {"ok": True, "service": "seele-asr", "model": os.environ.get("P0_ASR_MODEL", "base")}


@app.post("/asr")
async def asr(request: Request):
    raw = await request.body()
    if len(raw) < 1000:
        return JSONResponse({"ok": False, "error": "audio too small"}, status_code=400)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    try:
        tmp.write(raw)
        tmp.close()
        segments, info = model.transcribe(
            tmp.name,
            language="zh",
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400},
            beam_size=5,
            temperature=0.0,
            initial_prompt=os.environ.get("P0_ASR_PROMPT", DEFAULT_PROMPT),
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
            log_prob_threshold=-1.0,
        )
        text = "".join(s.text for s in segments).strip()
        if info.duration < 0.8:
            text = ""
        return {"ok": True, "text": text, "duration": round(info.duration, 2)}
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)
    finally:
        try:
            os.unlink(tmp.name)
        except OSError:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9881)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port)
