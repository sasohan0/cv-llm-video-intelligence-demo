# CV + LLM Video Intelligence Demo

A production-style AI engineering demo for roles that require **Python/FastAPI**, **YOLO/OpenCV/FFmpeg**, **Redis/Celery**, **WebSockets**, and **LLM structured reporting**.

This is not a chatbot demo. It is a realistic backend product slice:

1. Upload an image or video.
2. Queue a detection job.
3. Run YOLO object detection.
4. Annotate media using OpenCV/FFmpeg-ready processing.
5. Stream job progress through WebSockets.
6. Return structured detections and an AI-style report.
7. Show results in a lightweight React dashboard.

## Why this project exists

This repo was built as a compact demonstration for AI Engineer roles where the hiring team wants proof of:

- Python backend engineering with FastAPI
- computer vision implementation with YOLO, OpenCV, and video files
- async processing with Celery and Redis
- REST API and WebSocket communication
- LLM integration with structured output fallback
- product thinking: upload → process → explain → review

## Architecture

```text
React UI
  | upload media / receive progress
  v
FastAPI REST + WebSocket API
  | creates job / saves file
  v
Celery Worker + Redis Broker
  | runs inference outside request cycle
  v
YOLO + OpenCV Video/Image Pipeline
  | writes annotated output + detection JSON
  v
Structured LLM / Heuristic Report
```

## Features

- `POST /api/jobs` — upload image/video and create an async detection job
- `GET /api/jobs/{job_id}` — retrieve status, detections, report, and output URL
- `GET /api/jobs` — list recent jobs
- `WS /ws/jobs/{job_id}` — stream live progress updates
- YOLO model selection via `MODEL_NAME`
- confidence threshold via `CONF_THRESHOLD`
- video frame sampling via `FRAME_STRIDE`
- optional OpenAI structured report through `OPENAI_API_KEY`
- local fallback report if no API key is configured

## Tech stack

### Backend

- Python 3.11
- FastAPI
- Celery
- Redis
- Ultralytics YOLO
- OpenCV
- FFmpeg installed in Docker image
- Pydantic
- OpenAI SDK, optional

### Frontend

- React
- Vite
- WebSocket progress updates

## Quick start: easiest local mode

This mode runs jobs as FastAPI background tasks. It is best for quick demos without Redis.

```bash
cd cv-llm-video-intelligence-demo
cp .env.example .env
./scripts/run_local.sh
```

Open the API docs:

```text
http://localhost:8000/docs
```

Health check:

```bash
curl http://localhost:8000/health
```

Upload an image or video:

```bash
./scripts/curl_demo.sh path/to/sample.jpg
```

## Full stack mode with Redis + Celery + React

```bash
cd cv-llm-video-intelligence-demo
cp .env.example .env
# optional: edit .env and add OPENAI_API_KEY

docker compose up --build
```

Open:

```text
Frontend: http://localhost:5173
Backend:  http://localhost:8000/docs
```

## Environment variables

```env
USE_CELERY=true
REDIS_URL=redis://redis:6379/0
MODEL_NAME=yolov8n.pt
CONF_THRESHOLD=0.35
FRAME_STRIDE=8
MAX_VIDEO_SECONDS=120
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
VITE_API_BASE=http://localhost:8000
```

## API examples

### Upload job

```bash
curl -X POST "http://localhost:8000/api/jobs" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.jpg"
```

### Get job detail

```bash
curl http://localhost:8000/api/jobs/<job_id>
```

### WebSocket progress

```text
ws://localhost:8000/ws/jobs/<job_id>
```

## Example output shape

```json
{
  "id": "...",
  "status": "completed",
  "progress": 100,
  "output_url": "/media/outputs/..._annotated.jpg",
  "detections": [
    {
      "label": "person",
      "confidence": 0.8721,
      "bbox_xyxy": [12.4, 40.1, 200.8, 390.2],
      "frame_index": null
    }
  ],
  "report": {
    "headline": "Detected 3 object classes in the image/jpeg",
    "summary": "...",
    "detected_objects": { "person": 2, "car": 1 },
    "risks_or_notes": ["..."],
    "suggested_next_steps": ["..."]
  }
}
```

## Production hardening roadmap

This demo intentionally keeps storage simple so it can be reviewed quickly. For production, I would add:

- PostgreSQL job/event persistence with SQLAlchemy or SQLModel
- signed object storage for uploaded/processed media
- request authentication and per-user job scoping
- job cancellation and retry policy
- GPU inference container profile
- ONNX/TensorRT benchmarking
- HLS/RTMP ingestion path for live video
- model observability: latency, error rate, false-positive feedback
- rate limits and file size restrictions
- background cleanup for old media files

## What I would explain in an interview

- Why inference should run outside the request-response cycle
- How Celery + Redis decouples upload from long-running video processing
- Why WebSockets are useful for progress visibility
- How frame stride trades off speed vs. detection granularity
- How confidence threshold affects false positives/false negatives
- Why structured LLM output is safer than free-form text for downstream systems
- How to move this from demo storage to PostgreSQL + object storage

## Known limitations

- The first YOLO run may download model weights.
- Local CPU video inference can be slow.
- The demo report uses a local heuristic unless `OPENAI_API_KEY` is configured.
- No custom model training is included; it uses a pretrained YOLO model by default.
- The current persistence layer is file-based for reviewer convenience.

## License

MIT
