from __future__ import annotations

import json
from collections import Counter

from app.config import settings
from app.models import Detection, VisionReport


def build_heuristic_report(detections: list[Detection], media_type: str) -> VisionReport:
    counts = Counter(item.label for item in detections)
    top_objects = ", ".join(f"{label} ({count})" for label, count in counts.most_common(5)) or "no confident objects"
    return VisionReport(
        headline=f"Detected {len(counts)} object classes in the {media_type}",
        summary=f"The pipeline found {top_objects}. This fallback report is generated locally when no OpenAI API key is configured.",
        detected_objects=dict(counts),
        risks_or_notes=[
            "Review false positives manually before using this output in a customer-facing workflow.",
            "Tune confidence threshold and frame stride for production accuracy/performance trade-offs.",
        ],
        suggested_next_steps=[
            "Add domain-specific classes or fine-tune YOLO if the target product requires custom detection.",
            "Store detection events in PostgreSQL for analytics and audit trails.",
            "Benchmark CPU vs GPU inference latency before production deployment.",
        ],
    )


def build_llm_report(detections: list[Detection], media_type: str) -> VisionReport:
    """Generate a structured report with OpenAI when OPENAI_API_KEY exists.

    The local heuristic report is used as a safe fallback so the demo remains
    runnable by reviewers without credentials.
    """
    if not settings.OPENAI_API_KEY:
        return build_heuristic_report(detections, media_type)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        counts = Counter(item.label for item in detections)
        schema = VisionReport.model_json_schema()
        response = client.responses.create(
            model=settings.OPENAI_MODEL,
            input=[
                {
                    "role": "system",
                    "content": "You are an AI product analyst. Return a strict JSON report for a production computer-vision pipeline.",
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "media_type": media_type,
                            "detected_objects": dict(counts),
                            "sample_detections": [d.model_dump() for d in detections[:25]],
                        }
                    ),
                },
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": "vision_report",
                    "schema": schema,
                    "strict": True,
                }
            },
        )
        return VisionReport.model_validate_json(response.output_text)
    except Exception:
        return build_heuristic_report(detections, media_type)
