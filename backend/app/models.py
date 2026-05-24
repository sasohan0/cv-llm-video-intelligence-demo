from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Detection(BaseModel):
    label: str
    confidence: float = Field(ge=0, le=1)
    bbox_xyxy: list[float] = Field(description="[x1, y1, x2, y2]")
    frame_index: int | None = None


class VisionReport(BaseModel):
    headline: str
    summary: str
    detected_objects: dict[str, int]
    risks_or_notes: list[str]
    suggested_next_steps: list[str]


class JobRecord(BaseModel):
    id: str
    status: JobStatus
    original_filename: str
    input_path: str
    output_path: str | None = None
    output_url: str | None = None
    media_type: str
    progress: int = 0
    detections: list[Detection] = []
    report: VisionReport | None = None
    error: str | None = None
    created_at: datetime
    updated_at: datetime
    metadata: dict[str, Any] = {}
