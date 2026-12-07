#!/usr/bin/env python3
"""
gamal-tts — local Egyptian-Arabic + English text-to-speech in your own voice.

Runs entirely on your machine. No API keys, no per-character cost.

  python app.py            # real mode: opens http://127.0.0.1:7860
  python app.py --mock     # UI only, no model (beep audio), for testing

The voice comes from voice/ref.wav plus its transcript in voice/ref.txt.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import struct
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VOICE_DIR = ROOT / "voice"
REF_WAV = VOICE_DIR / "ref.wav"
REF_TXT = VOICE_DIR / "ref.txt"
OUT_DIR = ROOT / "output"

MODEL_ID = os.environ.get("TTS_MODEL", "mohammedaly22/VoiceTut-TTS")
DEVICE = os.environ.get("TTS_DEVICE", "auto")          # auto | cpu | cuda
DTYPE = os.environ.get("TTS_DTYPE", "auto")            # auto | float32 | float16 | bfloat16
MAX_CHARS = 600

_model = None
_model_lock = threading.Lock()
_gen_lock = threading.Lock()

MOCK = False


# ---------------------------------------------------------------- model / synth

def resolve_device_dtype():
    device = DEVICE
    dtype = DTYPE
    if device == "auto":
        try:
            import torch

            device = "cuda" if torch.cuda.is_available() else "cpu"
        except Exception:
            device = "cpu"
    if dtype == "auto":
        dtype = "float16" if device == "cuda" else "float32"
    return device, dtype


def load_model():
    global _model
    if _model is not None:
        return _model
    with _model_lock:
        if _model is None:
            from voicetut_tts import VoiceTutTTS

            device, dtype = resolve_device_dtype()
            print(f"[tts] loading {MODEL_ID} on {device} ({dtype}) — first run downloads ~2 GB", flush=True)
            t0 = time.time()
            _model = VoiceTutTTS.from_pretrained(MODEL_ID, device=device, dtype=dtype, language="arz")
            print(f"[tts] model ready in {time.time() - t0:.1f}s", flush=True)
    return _model


def reference():
    """Reference clip + its transcript. Returns (path or None, text or None)."""
    wav = str(REF_WAV) if REF_WAV.exists() else None
    txt = None
    if REF_TXT.exists():
        txt = REF_TXT.read_text(encoding="utf-8").strip() or None
    return wav, txt


def synthesize(text: str, out_path: Path) -> float:
    """Generate speech into out_path. Returns seconds of audio."""
    t0 = time.time()
    ref_audio, ref_text = reference()
    model = load_model()
    model.synthesize(text, ref_audio=ref_audio, ref_text=ref_text, output=str(out_path))
    print(f"[tts] {len(text)} chars -> {out_path.name} in {time.time() - t0:.1f}s", flush=True)
    with wave.open(str(out_path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def mock_wav(text: str, out_path: Path) -> float:
    """Placeholder tone so the UI can be tested without the model."""
    seconds = min(3.0, 0.6 + len(text) / 40.0)
    rate = 24000
    frames = int(rate * seconds)
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        for i in range(frames):
            env = min(1.0, i / 400.0, (frames - i) / 400.0)
            sample = int(6000 * env * math.sin(2 * math.pi * 440 * i / rate))
            w.writeframes(struct.pack("<h", sample))
    return seconds


# ---------------------------------------------------------------- http server

class Handler(BaseHTTPRequestHandler):
    server_version = "gamal-tts"

    def log_message(self, fmt, *args):  # quieter console
        pass

    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            page = (ROOT / "index.html").read_bytes()
            self._send(200, page, "text/html; charset=utf-8")
        elif path == "/api/state":
            ref_audio, ref_text = reference()
            device, dtype = resolve_device_dtype()
            self._json(200, {
                "mock": MOCK,
                "model": MODEL_ID,
                "device": device,
                "dtype": dtype,
                "reference": bool(ref_audio),
                "reference_text": bool(ref_text),
                "loaded": _model is not None,
            })
        elif path.startswith("/output/"):
            name = Path(path).name
            target = OUT_DIR / name
            if target.exists() and target.suffix == ".wav":
                self._send(200, target.read_bytes(), "audio/wav")
            else:
                self._json(404, {"error": "not found"})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        path = self.path.split("?")[0]
        if path == "/api/tts":
            self._tts()
        elif path == "/api/reference":
            self._reference_upload()
        else:
            self._json(404, {"error": "not found"})

    def _tts(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self._json(400, {"error": "bad request"})
            return
        text = (payload.get("text") or "").strip()
        if not text:
            self._json(400, {"error": "اكتب نص الأول."})
            return
        if len(text) > MAX_CHARS:
            self._json(400, {"error": f"النص طويل ({len(text)} حرف). الحد {MAX_CHARS} حرف للمرة الواحدة."})
            return

        if not MOCK:
            ref_audio, _ = reference()
            if not ref_audio:
                self._json(400, {"error": "مفيش مقطع مرجعي. ارفعه من «تغيير الصوت المرجعي» أو حط voice/ref.wav + voice/ref.txt."})
                return

        OUT_DIR.mkdir(exist_ok=True)
        name = f"tts-{int(time.time() * 1000)}.wav"
        out_path = OUT_DIR / name
        started = time.time()
        try:
            with _gen_lock:  # one generation at a time
                if MOCK:
                    seconds = mock_wav(text, out_path)
                else:
                    seconds = synthesize(text, out_path)
        except Exception as exc:  # surface the real reason in the page
            self._json(500, {"error": f"{type(exc).__name__}: {exc}"})
            return
        self._json(200, {
            "url": f"/output/{name}",
            "audio_seconds": round(seconds, 2),
            "gen_seconds": round(time.time() - started, 1),
        })

    def _reference_upload(self):
        """Save a new reference clip (+ optional transcript) from the browser."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self._json(400, {"error": "bad request"})
            return
        data = payload.get("wav_base64")
        text = (payload.get("text") or "").strip()
        if not data:
            self._json(400, {"error": "مفيش ملف صوتي."})
            return
        import base64

        try:
            raw = base64.b64decode(data.split(",")[-1])
        except Exception:
            self._json(400, {"error": "الملف مش مقروء."})
            return
        if len(raw) > 40 * 1024 * 1024:
            self._json(400, {"error": "الملف كبير أوي (الحد 40 ميجا)."})
            return
        VOICE_DIR.mkdir(exist_ok=True)
        REF_WAV.write_bytes(raw)
        if text:
            REF_TXT.write_text(text, encoding="utf-8")
        self._json(200, {"saved": True, "bytes": len(raw), "has_text": bool(text)})


def main():
    global MOCK
    ap = argparse.ArgumentParser(description="Local TTS in your own voice")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--mock", action="store_true", help="UI only, no model")
    ap.add_argument("--preload", action="store_true", help="load the model at startup")
    args = ap.parse_args()

    MOCK = args.mock
    if args.preload and not MOCK:
        load_model()

    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"[tts] {'MOCK' if MOCK else 'READY'} → http://{args.host}:{args.port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[tts] bye")


if __name__ == "__main__":
    main()
