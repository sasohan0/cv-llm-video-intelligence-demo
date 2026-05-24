from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Callable

import cv2
from ultralytics import YOLO

from app.models import Detection

ProgressCallback = Callable[[int, str], None]


def _result_to_detections(result, frame_index: int | None = None) -> list[Detection]:
    detections: list[Detection] = []
    names = result.names or {}
    if result.boxes is None:
        return detections

    for box in result.boxes:
        cls_id = int(box.cls[0].item())
        confidence = float(box.conf[0].item())
        bbox = [float(v) for v in box.xyxy[0].tolist()]
        detections.append(
            Detection(
                label=str(names.get(cls_id, cls_id)),
                confidence=round(confidence, 4),
                bbox_xyxy=[round(v, 2) for v in bbox],
                frame_index=frame_index,
            )
        )
    return detections


def aggregate_detections(detections: list[Detection]) -> dict[str, int]:
    return dict(Counter(item.label for item in detections))


def process_image(
    *,
    input_path: Path,
    output_path: Path,
    model_name: str,
    conf_threshold: float,
) -> list[Detection]:
    model = YOLO(model_name)
    results = model.predict(source=str(input_path), conf=conf_threshold, verbose=False)
    result = results[0]
    annotated = result.plot()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), annotated)
    return _result_to_detections(result)


def process_video(
    *,
    input_path: Path,
    output_path: Path,
    model_name: str,
    conf_threshold: float,
    frame_stride: int,
    max_video_seconds: int,
    progress_cb: ProgressCallback | None = None,
) -> list[Detection]:
    model = YOLO(model_name)
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1280)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 720)
    max_frames = min(total_frames, int(max_video_seconds * fps)) if total_frames else int(max_video_seconds * fps)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    detections: list[Detection] = []
    last_annotated = None
    frame_index = 0

    while frame_index < max_frames:
        ok, frame = cap.read()
        if not ok:
            break

        if frame_index % frame_stride == 0:
            result = model.predict(source=frame, conf=conf_threshold, verbose=False)[0]
            detections.extend(_result_to_detections(result, frame_index=frame_index))
            last_annotated = result.plot()
            writer.write(last_annotated)
        else:
            writer.write(last_annotated if last_annotated is not None else frame)

        frame_index += 1
        if progress_cb and frame_index % max(1, frame_stride * 5) == 0:
            progress = int(10 + min(80, (frame_index / max(max_frames, 1)) * 80))
            progress_cb(progress, f"Processed {frame_index}/{max_frames} frames")

    cap.release()
    writer.release()
    if progress_cb:
        progress_cb(95, "Finished video annotation")
    return detections
