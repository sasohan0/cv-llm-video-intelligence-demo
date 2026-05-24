from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.models import JobRecord, JobStatus
from app.store import create_job, get_job, list_jobs
from app.tasks import process_job, run_detection_task

app = FastAPI(title=settings.APP_NAME, version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=str(settings.STORAGE_DIR)), name="media")


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {"status": "ok", "use_celery": settings.USE_CELERY, "model": settings.MODEL_NAME}


@app.post("/api/jobs", response_model=JobRecord, status_code=202)
async def create_detection_job(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
) -> JobRecord:
    suffix = Path(file.filename or "upload").suffix.lower()
    if suffix not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {suffix}")

    job_id = uuid4().hex
    safe_name = f"{job_id}{suffix}"
    input_path = settings.INPUT_DIR / safe_name

    with input_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    job = create_job(
        job_id=job_id,
        original_filename=file.filename or safe_name,
        input_path=str(input_path),
        media_type=file.content_type or "application/octet-stream",
    )

    if settings.USE_CELERY:
        run_detection_task.delay(job_id)
    else:
        background_tasks.add_task(process_job, job_id)
    return job


@app.get("/api/jobs", response_model=list[JobRecord])
def recent_jobs(limit: int = 20) -> list[JobRecord]:
    return list_jobs(limit=limit)


@app.get("/api/jobs/{job_id}", response_model=JobRecord)
def job_detail(job_id: str) -> JobRecord:
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.websocket("/ws/jobs/{job_id}")
async def job_progress_socket(websocket: WebSocket, job_id: str) -> None:
    await websocket.accept()
    try:
        while True:
            job = get_job(job_id)
            if not job:
                await websocket.send_json({"error": "Job not found"})
                await websocket.close(code=1008)
                return
            await websocket.send_json(job.model_dump(mode="json"))
            if job.status in {JobStatus.COMPLETED, JobStatus.FAILED}:
                await websocket.close()
                return
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        return


@app.exception_handler(Exception)
async def unhandled_exception_handler(_, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": str(exc)})
