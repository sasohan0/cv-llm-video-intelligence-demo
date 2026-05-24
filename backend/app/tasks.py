from __future__ import annotations

from pathlib import Path

from app.celery_app import celery_app
from app.config import settings
from app.models import JobStatus
from app.services.detector import aggregate_detections, process_image, process_video
from app.services.reporting import build_llm_report
from app.store import get_job, update_job

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv"}


def process_job(job_id: str) -> None:
    job = get_job(job_id)
    if not job:
        raise KeyError(f"Unknown job_id={job_id}")

    input_path = Path(job.input_path)
    ext = input_path.suffix.lower()
    output_ext = ".jpg" if ext in IMAGE_EXTENSIONS else ".mp4"
    output_path = settings.OUTPUT_DIR / f"{job_id}_annotated{output_ext}"

    try:
        update_job(job_id, status=JobStatus.PROCESSING, progress=5, error=None)

        def progress_cb(progress: int, message: str) -> None:
            update_job(job_id, progress=progress, metadata={"progress_message": message})

        if ext in IMAGE_EXTENSIONS:
            detections = process_image(
                input_path=input_path,
                output_path=output_path,
                model_name=settings.MODEL_NAME,
                conf_threshold=settings.CONF_THRESHOLD,
            )
            progress_cb(90, "Image detection complete")
        elif ext in VIDEO_EXTENSIONS:
            detections = process_video(
                input_path=input_path,
                output_path=output_path,
                model_name=settings.MODEL_NAME,
                conf_threshold=settings.CONF_THRESHOLD,
                frame_stride=settings.FRAME_STRIDE,
                max_video_seconds=settings.MAX_VIDEO_SECONDS,
                progress_cb=progress_cb,
            )
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

        report = build_llm_report(detections, media_type=job.media_type)
        update_job(
            job_id,
            status=JobStatus.COMPLETED,
            progress=100,
            output_path=str(output_path),
            output_url=f"/media/outputs/{output_path.name}",
            detections=[d.model_dump() for d in detections],
            report=report.model_dump(),
            metadata={"object_counts": aggregate_detections(detections)},
        )
    except Exception as exc:
        update_job(job_id, status=JobStatus.FAILED, progress=100, error=str(exc))
        raise


@celery_app.task(name="app.tasks.run_detection_task")
def run_detection_task(job_id: str) -> None:
    process_job(job_id)
