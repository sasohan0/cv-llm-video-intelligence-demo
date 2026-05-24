from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings
from app.models import JobRecord, JobStatus

_lock = threading.RLock()


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _load_raw() -> dict[str, Any]:
    settings.ensure_dirs()
    with _lock:
        try:
            return json.loads(settings.JOB_DB_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}


def _save_raw(data: dict[str, Any]) -> None:
    settings.ensure_dirs()
    with _lock:
        tmp = Path(str(settings.JOB_DB_PATH) + ".tmp")
        tmp.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        tmp.replace(settings.JOB_DB_PATH)


def create_job(*, job_id: str, original_filename: str, input_path: str, media_type: str) -> JobRecord:
    now = _now()
    job = JobRecord(
        id=job_id,
        status=JobStatus.QUEUED,
        original_filename=original_filename,
        input_path=input_path,
        media_type=media_type,
        created_at=now,
        updated_at=now,
    )
    data = _load_raw()
    data[job_id] = job.model_dump(mode="json")
    _save_raw(data)
    return job


def get_job(job_id: str) -> JobRecord | None:
    data = _load_raw()
    item = data.get(job_id)
    return JobRecord.model_validate(item) if item else None


def list_jobs(limit: int = 20) -> list[JobRecord]:
    data = _load_raw()
    jobs = [JobRecord.model_validate(item) for item in data.values()]
    jobs.sort(key=lambda item: item.created_at, reverse=True)
    return jobs[:limit]


def update_job(job_id: str, **updates: Any) -> JobRecord:
    data = _load_raw()
    if job_id not in data:
        raise KeyError(f"Unknown job_id={job_id}")
    current = data[job_id]
    current.update(updates)
    current["updated_at"] = _now().isoformat()
    data[job_id] = current
    _save_raw(data)
    return JobRecord.model_validate(current)
