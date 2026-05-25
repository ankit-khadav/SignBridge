import sys
import tempfile
from pathlib import Path

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils import config
from phase1.model.model_loader import load_model
from phase2.asr.whisper_engine import WhisperEngine
from phase2.nlp.gloss_mapper import GlossMapper

app = FastAPI(title="SignBridge API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_model = None
_asr = None
_mapper = GlossMapper()
IMAGE_BANK = ROOT / "phase2" / "signs" / "image_bank"


def get_model():
    global _model
    if _model is None:
        print("Loading prediction model...")
        _model = load_model(
            config.MODEL_BACKEND,
            model_path=config.MODEL_PATH,
            label_map_path=config.LABEL_MAP_PATH,
        )
        print("Prediction model ready.")
    return _model


def get_asr():
    global _asr
    if _asr is None:
        print(f"Loading Whisper '{config.WHISPER_MODEL}'...")
        _asr = WhisperEngine(model_size=config.WHISPER_MODEL)
        print("Whisper ready.")
    return _asr


@app.on_event("startup")
async def startup():
    get_model()


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "model_loaded": _model is not None,
        "asr_loaded": _asr is not None,
    }


@app.get("/api/signs/{token}")
async def get_sign_image(token: str):
    path = IMAGE_BANK / f"{token}.jpg"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Sign image not found")
    return FileResponse(str(path), media_type="image/jpeg")


@app.websocket("/ws/predict")
async def ws_predict(ws: WebSocket):
    await ws.accept()
    model = get_model()
    try:
        while True:
            msg = await ws.receive_json()
            vec = msg.get("landmarks")
            if vec is None or len(vec) != 63:
                await ws.send_json({"error": "expected 63-dim landmarks array"})
                continue
            arr = np.array(vec, dtype=np.float32)
            label, conf, top5 = model.predict(arr, top_k=5)
            await ws.send_json({
                "label": label,
                "confidence": float(conf),
                "top5": [[t[0], float(t[1])] for t in top5],
            })
    except WebSocketDisconnect:
        return
    except Exception as e:
        try:
            await ws.send_json({"error": str(e)})
        except Exception:
            pass


@app.post("/api/asr")
async def asr_endpoint(file: UploadFile = File(...)):
    import wave

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        with wave.open(tmp_path, "rb") as wf:
            n_frames = wf.getnframes()
            sample_rate = wf.getframerate()
            n_channels = wf.getnchannels()
            sample_width = wf.getsampwidth()
            raw = wf.readframes(n_frames)

        if sample_width != 2:
            raise HTTPException(status_code=400, detail=f"Unsupported sample width: {sample_width}")

        audio_np = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if n_channels > 1:
            audio_np = audio_np.reshape(-1, n_channels).mean(axis=1)

        if sample_rate != 16000:
            new_len = int(len(audio_np) * 16000 / sample_rate)
            audio_np = np.interp(
                np.linspace(0, len(audio_np), new_len, endpoint=False),
                np.arange(len(audio_np)),
                audio_np,
            ).astype(np.float32)

        asr = get_asr()
        text = asr.transcribe(audio_np, language=config.ASR_LANGUAGE)
        tokens = _mapper.to_gloss(text)
        skipped = _mapper.last_skipped()
        return {"transcript": text, "tokens": tokens, "skipped": skipped}
    finally:
        Path(tmp_path).unlink(missing_ok=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)