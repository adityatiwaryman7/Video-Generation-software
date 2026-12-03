"""
Aagron Smart Board AI Teacher — Local Web Frontend & REST API Server
Run with:
  .\.venv_smartboard\Scripts\python.exe -m uvicorn smart_board.web.server:app --host 127.0.0.1 --port 8000
"""

import os
import sys
import uuid
import json
import time
import threading
import subprocess
from typing import Dict, Any, Optional, List

ROOT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from smart_board.planner.llm_client import load_dotenv_file, SUGGESTED_LUCIDE_ICONS

load_dotenv_file(os.path.join(ROOT_DIR, ".env"))

app = FastAPI(
    title="Aagron Smart Board AI Teacher Studio",
    description="Local Web UI & REST API for generating multi-chapter tutorial videos with Manim, Lucide Vector Doodles, Edge Neural TTS, and LLM APIs.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUT_DIR = os.path.join(ROOT_DIR, "smart_board", "output")
JOBS_DIR = os.path.join(ROOT_DIR, "smart_board", "jobs")
WEB_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(JOBS_DIR, exist_ok=True)

# In-memory job tracker
JOBS: Dict[str, Dict[str, Any]] = {}


class GenerateTopicRequest(BaseModel):
    topic: str = Field(..., min_length=2, description="Any tutorial topic (e.g., 'Python Decorators', 'The Indus Valley Civilization')")
    duration: int = Field(5, ge=1, le=20, description="Target duration in minutes (1 chapter per minute)")
    lang: str = Field("en", pattern="^(en|hi)$", description="Narration language: en or hi")
    theme: str = Field("whiteboard", pattern="^(whiteboard|blackboard)$", description="Board theme")
    quality: str = Field("fast", pattern="^(fast|hd)$", description="Render profile: fast (720p/24fps) or hd (1080p/30fps)")
    provider: str = Field("auto", pattern="^(auto|gemini|openai|custom|none)$", description="LLM API provider")
    api_key: Optional[str] = Field(None, description="Optional API key (overrides .env)")
    model: Optional[str] = Field(None, description="Optional LLM model name")
    base_url: Optional[str] = Field(None, description="Optional custom OpenAI-compatible base URL")
    subtitles: bool = Field(True, description="Embed toggleable soft subtitles (CC ON/OFF) in MP4 & generate .srt")


class GenerateLessonRequest(BaseModel):
    lesson_json: Dict[str, Any] = Field(..., description="Custom lesson specification JSON")
    theme: str = Field("whiteboard", pattern="^(whiteboard|blackboard)$")


def _run_subprocess_job(job_id: str, cmd: List[str], extra_env: Optional[Dict[str, str]] = None) -> None:
    job = JOBS[job_id]
    job["status"] = "running"
    job["started_at"] = time.time()

    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if extra_env:
        env.update(extra_env)

    try:
        proc = subprocess.Popen(
            cmd,
            cwd=ROOT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )

        mp4_path = None
        srt_path = None
        for line in iter(proc.stdout.readline, ""):
            clean = line.rstrip()
            if clean:
                job["logs"].append(clean)
                if len(job["logs"]) > 200:
                    job["logs"] = job["logs"][-200:]
                if "Finished Video:" in clean:
                    mp4_path = clean.split("Finished Video:", 1)[1].strip()
                elif "Subtitles:" in clean:
                    srt_path = clean.split("Subtitles:", 1)[1].strip()

        proc.wait()
        job["elapsed_seconds"] = round(time.time() - job["started_at"], 2)

        if proc.returncode == 0 and mp4_path and os.path.exists(mp4_path):
            job["status"] = "completed"
            job["mp4_filename"] = os.path.basename(mp4_path)
            job["mp4_url"] = f"/api/videos/{os.path.basename(mp4_path)}"
            if srt_path and os.path.exists(srt_path):
                job["srt_filename"] = os.path.basename(srt_path)
                job["srt_url"] = f"/api/videos/{os.path.basename(srt_path)}"
                job["vtt_url"] = f"/api/subtitles/{os.path.basename(srt_path)}"
        else:
            job["status"] = "failed"
            job["error"] = f"Process exited with code {proc.returncode}"
    except Exception as e:
        job["status"] = "failed"
        job["error"] = str(e)
        job["elapsed_seconds"] = round(time.time() - job["started_at"], 2)


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    index_path = os.path.join(WEB_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="Frontend index.html not found")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "Aagron Smart Board AI Teacher Studio",
        "env_keys": {
            "gemini_configured": bool(os.environ.get("GEMINI_API_KEY")),
            "openai_configured": bool(os.environ.get("OPENAI_API_KEY")),
        },
        "output_dir": OUTPUT_DIR,
    }


@app.get("/api/doodles")
def list_suggested_doodles():
    return {"doodles": SUGGESTED_LUCIDE_ICONS}


@app.post("/api/generate")
def generate_topic_video(req: GenerateTopicRequest):
    job_id = uuid.uuid4().hex[:10]
    JOBS[job_id] = {
        "job_id": job_id,
        "type": "topic",
        "topic": req.topic,
        "duration": req.duration,
        "lang": req.lang,
        "theme": req.theme,
        "quality": req.quality,
        "provider": req.provider,
        "status": "queued",
        "logs": [f"Queued job {job_id} for topic: '{req.topic}' ({req.duration}m, {req.lang}, {req.quality})"],
        "mp4_filename": None,
        "mp4_url": None,
        "srt_filename": None,
        "srt_url": None,
        "error": None,
        "elapsed_seconds": 0.0,
    }

    cmd = [
        sys.executable,
        os.path.join(ROOT_DIR, "smart_board", "cli.py"),
        "--topic", req.topic,
        "--duration", str(req.duration),
        "--lang", req.lang,
        "--theme", req.theme,
        "--quality", req.quality,
        "--provider", req.provider,
        "--subtitles", "on" if req.subtitles else "off",
    ]
    if req.model:
        cmd.extend(["--model", req.model])
    if req.base_url:
        cmd.extend(["--base-url", req.base_url])

    # Pass API key securely via environment variable rather than CLI args
    extra_env: Dict[str, str] = {}
    if req.api_key:
        if req.provider == "gemini" or (req.provider == "auto" and req.api_key.startswith("AIza")):
            extra_env["GEMINI_API_KEY"] = req.api_key
        else:
            extra_env["OPENAI_API_KEY"] = req.api_key

    t = threading.Thread(target=_run_subprocess_job, args=(job_id, cmd, extra_env), daemon=True)
    t.start()
    return {"job_id": job_id, "status": "queued"}


@app.post("/api/generate-lesson")
def generate_custom_lesson_video(req: GenerateLessonRequest):
    job_id = uuid.uuid4().hex[:10]
    lesson_path = os.path.join(JOBS_DIR, f"custom_lesson_{job_id}.json")
    with open(lesson_path, "w", encoding="utf-8") as f:
        json.dump(req.lesson_json, f, indent=2, ensure_ascii=False)

    topic_label = req.lesson_json.get("topic", f"Custom Lesson {job_id}")
    JOBS[job_id] = {
        "job_id": job_id,
        "type": "custom_lesson",
        "topic": topic_label,
        "theme": req.theme,
        "status": "queued",
        "logs": [f"Queued custom JSON lesson job {job_id}: '{topic_label}'"],
        "mp4_filename": None,
        "mp4_url": None,
        "srt_filename": None,
        "srt_url": None,
        "error": None,
        "elapsed_seconds": 0.0,
    }

    cmd = [
        sys.executable,
        os.path.join(ROOT_DIR, "smart_board", "cli.py"),
        "--lesson", lesson_path,
        "--theme", req.theme,
    ]
    t = threading.Thread(target=_run_subprocess_job, args=(job_id, cmd, None), daemon=True)
    t.start()
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/jobs/{job_id}")
def get_job_status(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    return JOBS[job_id]


@app.get("/api/videos")
def list_videos():
    videos = []
    if os.path.exists(OUTPUT_DIR):
        for fname in os.listdir(OUTPUT_DIR):
            if fname.endswith(".mp4"):
                fpath = os.path.join(OUTPUT_DIR, fname)
                stat = os.stat(fpath)
                srt_name = fname[:-4] + ".srt"
                has_srt = os.path.exists(os.path.join(OUTPUT_DIR, srt_name))
                videos.append({
                    "filename": fname,
                    "url": f"/api/videos/{fname}",
                    "srt_url": f"/api/videos/{srt_name}" if has_srt else None,
                    "vtt_url": f"/api/subtitles/{srt_name}" if has_srt else None,
                    "size_mb": round(stat.st_size / (1024 * 1024), 2),
                    "modified_at": stat.st_mtime,
                })
    videos.sort(key=lambda x: x["modified_at"], reverse=True)
    return {"videos": videos}


@app.get("/api/subtitles/{filename}")
def get_webvtt_subtitles(filename: str):
    """Converts a .srt file to WebVTT on-the-fly for HTML5 <video><track> CC toggle."""
    import re
    safe_name = os.path.basename(filename)
    fpath = os.path.join(OUTPUT_DIR, safe_name)
    if not os.path.exists(fpath):
        raise HTTPException(status_code=404, detail="Subtitle file not found")
    with open(fpath, "r", encoding="utf-8", errors="replace") as f:
        srt_text = f.read()
    # Convert SRT timestamps (00:00:01,500) to WebVTT (00:00:01.500)
    vtt_body = re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", srt_text)
    vtt = "WEBVTT\n\n" + vtt_body
    return PlainTextResponse(content=vtt, media_type="text/vtt; charset=utf-8")


@app.get("/api/videos/{filename}")
def download_or_stream_video(filename: str):
    # Prevent path traversal
    safe_name = os.path.basename(filename)
    fpath = os.path.join(OUTPUT_DIR, safe_name)
    if not os.path.exists(fpath):
        raise HTTPException(status_code=404, detail="File not found")
    media_type = "video/mp4" if safe_name.endswith(".mp4") else "text/plain; charset=utf-8"
    return FileResponse(fpath, media_type=media_type, filename=safe_name)
