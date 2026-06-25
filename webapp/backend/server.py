"""FastAPI backend: logo upload → Claude Vision → headless Blender → GLB → WebSocket.
Also proxies lip-sync requests to the Azure GPU machine (SadTalker + edge-tts).
"""
import asyncio
import json
import os
import shutil
import subprocess
import uuid
from pathlib import Path

import aiofiles
import httpx
from fastapi import FastAPI, File, Form, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from logo_analyzer import analyze_logo, default_trigunai_params
from blender_generator import generate_script

# ── Config ────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
WEBAPP_DIR  = BASE_DIR.parent
FRONTEND    = WEBAPP_DIR / "frontend"
JOBS_DIR    = WEBAPP_DIR / "jobs"
JOBS_DIR.mkdir(exist_ok=True)

BLENDER_BIN = os.environ.get(
    "BLENDER_BIN",
    "/Applications/Blender.app/Contents/MacOS/Blender"
)

# Azure GPU machine running SadTalker
SADTALKER_BASE = os.environ.get("SADTALKER_URL", "http://20.17.162.96/sadtalker")

EXISTING_GLB = (
    Path("/Users/deepakkumarrai/Documents/Blender-Antigravity/EXPORTS/3d/TrigunAI_Logo.glb")
)

app = FastAPI(title="Logo3D API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
app.mount("/static", StaticFiles(directory=str(FRONTEND / "static")), name="static")

# Active WebSocket connections keyed by job_id
_ws_clients: dict[str, WebSocket] = {}


# ── Helpers ───────────────────────────────────────────────────────────────────
async def _ws_send(job_id: str, data: dict):
    ws = _ws_clients.get(job_id)
    if ws:
        try:
            await ws.send_text(json.dumps(data))
        except Exception:
            pass


async def _run_blender(script_path: str, timeout: int = 180) -> tuple[bool, str]:
    """Run headless Blender and return (success, log_output)."""
    if not Path(BLENDER_BIN).exists():
        return False, f"Blender not found at {BLENDER_BIN}"

    proc = await asyncio.create_subprocess_exec(
        BLENDER_BIN, "--background", "--python", script_path,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    try:
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=timeout)
        log = stdout.decode("utf-8", errors="replace")
        return proc.returncode == 0, log
    except asyncio.TimeoutError:
        proc.kill()
        return False, "Blender timed out"


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return FileResponse(str(FRONTEND / "index.html"))


@app.get("/favicon.ico")
async def favicon():
    ico = FRONTEND / "static" / "favicon.ico"
    if ico.exists():
        return FileResponse(str(ico))
    return FileResponse(str(FRONTEND / "index.html"))


@app.get("/model/default")
async def get_default_model():
    if EXISTING_GLB.exists():
        return FileResponse(str(EXISTING_GLB), media_type="model/gltf-binary")
    return {"error": "No default model found"}


@app.get("/model/{job_id}")
async def get_model(job_id: str):
    glb = JOBS_DIR / job_id / "logo.glb"
    if not glb.exists():
        if EXISTING_GLB.exists():
            return FileResponse(str(EXISTING_GLB), media_type="model/gltf-binary")
        return {"error": "GLB not ready"}
    return FileResponse(str(glb), media_type="model/gltf-binary")


@app.post("/upload")
async def upload_logo(file: UploadFile = File(...)):
    """Receive logo image, kick off analysis + Blender job, return job_id."""
    job_id = str(uuid.uuid4())[:8]
    job_dir = JOBS_DIR / job_id
    job_dir.mkdir(parents=True)

    # Save upload
    img_path = job_dir / file.filename
    async with aiofiles.open(img_path, "wb") as f:
        await f.write(await file.read())

    # Fire pipeline in background
    asyncio.create_task(_pipeline(job_id, img_path))

    return {"job_id": job_id}


async def _pipeline(job_id: str, img_path: Path):
    job_dir = JOBS_DIR / job_id

    # 1) Analyze logo
    await _ws_send(job_id, {"stage": "analyzing", "msg": "Analyzing logo with Claude Vision…"})
    try:
        img_bytes = img_path.read_bytes()
        suffix = img_path.suffix.lower()
        mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                ".webp": "image/webp", ".gif": "image/gif"}.get(suffix, "image/png")
        params = analyze_logo(img_bytes, mime)
    except Exception as e:
        # Use TrigunAI defaults if Vision fails
        params = default_trigunai_params()
        await _ws_send(job_id, {"stage": "analyzing", "msg": f"Vision fallback: {e}"})

    (job_dir / "params.json").write_text(json.dumps(params, indent=2))
    await _ws_send(job_id, {
        "stage": "analyzed",
        "msg": f"Detected: {params['brand_name']} — {params['description']}",
        "params": params,
    })

    # 2) Generate Blender script
    glb_out = str(job_dir / "logo.glb")
    script = generate_script(params, glb_out)
    script_path = job_dir / "build.py"
    script_path.write_text(script)
    await _ws_send(job_id, {"stage": "scripting", "msg": "Blender script generated…"})

    # 3) Run headless Blender
    await _ws_send(job_id, {"stage": "rendering", "msg": "Running headless Blender (may take 30-90s)…"})
    ok, log = await _run_blender(str(script_path))
    (job_dir / "blender.log").write_text(log)

    if ok and Path(glb_out).exists():
        await _ws_send(job_id, {
            "stage": "done",
            "msg": "3D model ready!",
            "glb_url": f"/model/{job_id}",
            "params": params,
        })
    else:
        # Fall back to pre-built GLB
        if EXISTING_GLB.exists():
            shutil.copy(EXISTING_GLB, glb_out)
            await _ws_send(job_id, {
                "stage": "done",
                "msg": "Using pre-built model (Blender unavailable)",
                "glb_url": f"/model/{job_id}",
                "params": params,
                "fallback": True,
            })
        else:
            await _ws_send(job_id, {
                "stage": "error",
                "msg": f"Blender failed: {log[-500:]}",
            })


# ── Lip-sync proxy routes ─────────────────────────────────────────────────────
@app.get("/lipsync/voices")
async def proxy_voices(locale: str = "en"):
    """Forward voice list from GPU machine."""
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{SADTALKER_BASE}/voices", params={"locale": locale})
        return r.json()


@app.post("/lipsync/speak")
async def proxy_speak(
    image:      UploadFile = File(...),
    text:       str        = Form(...),
    voice:      str        = Form("en-US-AriaNeural"),
    rate:       str        = Form("+0%"),
    pitch:      str        = Form("+0Hz"),
    enhancer:   str        = Form("gfpgan"),
    still:      str        = Form("true"),
    preprocess: str        = Form("crop"),
):
    """
    Proxy to GPU machine: face photo + text → TTS + SadTalker → MP4.
    Streams the MP4 back as it arrives.
    """
    img_bytes = await image.read()
    files = {"image": (image.filename or "avatar.jpg", img_bytes, image.content_type or "image/jpeg")}
    data  = {
        "text": text, "voice": voice, "rate": rate, "pitch": pitch,
        "enhancer": enhancer, "still": still, "preprocess": preprocess,
    }

    async with httpx.AsyncClient(timeout=700) as client:
        try:
            r = await client.post(f"{SADTALKER_BASE}/speak", files=files, data=data)
        except httpx.ConnectError:
            return {"error": "GPU machine unreachable"}

        if r.status_code != 200:
            return {"error": f"SadTalker error {r.status_code}: {r.text[:300]}"}

        return StreamingResponse(
            iter([r.content]),
            media_type="video/mp4",
            headers={"Content-Disposition": "inline; filename=lipsync.mp4"},
        )


@app.post("/lipsync/upload")
async def proxy_lipsync(
    image: UploadFile = File(...),
    audio: UploadFile = File(...),
    enhancer:   str = Form("gfpgan"),
    still:      str = Form("true"),
    preprocess: str = Form("crop"),
):
    """Proxy: face photo + audio file → SadTalker → MP4."""
    img_bytes = await image.read()
    aud_bytes = await audio.read()
    files = {
        "image": (image.filename or "avatar.jpg", img_bytes, image.content_type or "image/jpeg"),
        "audio": (audio.filename  or "audio.wav",  aud_bytes, audio.content_type  or "audio/wav"),
    }
    data = {"enhancer": enhancer, "still": still, "preprocess": preprocess}

    async with httpx.AsyncClient(timeout=700) as client:
        try:
            r = await client.post(f"{SADTALKER_BASE}/lipsync", files=files, data=data)
        except httpx.ConnectError:
            return {"error": "GPU machine unreachable"}
        if r.status_code != 200:
            return {"error": f"SadTalker error {r.status_code}: {r.text[:300]}"}
        return StreamingResponse(
            iter([r.content]),
            media_type="video/mp4",
            headers={"Content-Disposition": "inline; filename=lipsync.mp4"},
        )


@app.get("/lipsync/health")
async def lipsync_health():
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.get(f"{SADTALKER_BASE}/health")
            return r.json()
    except Exception as e:
        return {"status": "unreachable", "error": str(e)}


@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await websocket.accept()
    _ws_clients[job_id] = websocket

    # If job already done, send GLB url immediately
    glb = JOBS_DIR / job_id / "logo.glb"
    if glb.exists():
        params_file = JOBS_DIR / job_id / "params.json"
        params = json.loads(params_file.read_text()) if params_file.exists() else {}
        await websocket.send_text(json.dumps({
            "stage": "done",
            "msg": "3D model ready!",
            "glb_url": f"/model/{job_id}",
            "params": params,
        }))

    try:
        while True:
            await asyncio.sleep(30)
            await websocket.send_text(json.dumps({"stage": "ping"}))
    except WebSocketDisconnect:
        _ws_clients.pop(job_id, None)
