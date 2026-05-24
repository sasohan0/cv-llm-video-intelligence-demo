# Architecture Notes

## Request lifecycle

1. A user uploads an image or video through the React UI or `POST /api/jobs`.
2. FastAPI validates the file extension and writes the raw file to `storage/inputs`.
3. A job record is created with `queued` status.
4. In local mode, FastAPI runs the task as a background task.
5. In full mode, FastAPI enqueues the job to Celery through Redis.
6. The worker loads the configured YOLO model and runs inference.
7. OpenCV writes an annotated image/video to `storage/outputs`.
8. The app generates either an OpenAI structured report or a local heuristic report.
9. The frontend receives job progress through WebSocket updates.

## Why this architecture

Long-running computer vision inference should not block the API request. The API should accept the media, validate it, create a job, and return quickly. A worker can then process the media independently, while the frontend polls or subscribes to progress.

## Key trade-offs

### Frame stride

A lower frame stride means more frames are analyzed, which improves temporal detail but increases runtime and cost. A higher frame stride is faster but may miss short-lived objects.

### Confidence threshold

A lower confidence threshold can surface more possible detections but increases false positives. A higher threshold reduces noise but may miss difficult objects.

### Local file persistence

File-based persistence keeps the demo easy to run. Production systems should use PostgreSQL for job metadata and object storage for media files.
