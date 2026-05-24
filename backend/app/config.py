from __future__ import annotations

import os
from pathlib import Path


class Settings:
    """Runtime settings for the demo.

    Defaults are chosen so the app can run locally without Docker. For the
    full Artech-style flow, run Redis + Celery and set USE_CELERY=true.
    """

    APP_NAME: str = "CV + LLM Video Intelligence API"
    BASE_DIR: Path = Path(__file__).resolve().parents[2]
    STORAGE_DIR: Path = Path(os.getenv("STORAGE_DIR", BASE_DIR / "storage"))
    INPUT_DIR: Path = STORAGE_DIR / "inputs"
    OUTPUT_DIR: Path = STORAGE_DIR / "outputs"
    JOB_DB_PATH: Path = STORAGE_DIR / "jobs.json"

    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    USE_CELERY: bool = os.getenv("USE_CELERY", "false").lower() == "true"
    MODEL_NAME: str = os.getenv("MODEL_NAME", "yolov8n.pt")
    CONF_THRESHOLD: float = float(os.getenv("CONF_THRESHOLD", "0.35"))
    FRAME_STRIDE: int = int(os.getenv("FRAME_STRIDE", "8"))
    MAX_VIDEO_SECONDS: int = int(os.getenv("MAX_VIDEO_SECONDS", "120"))

    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    ALLOWED_EXTENSIONS: set[str] = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".mp4",
        ".mov",
        ".avi",
        ".mkv",
    }

    @classmethod
    def ensure_dirs(cls) -> None:
        cls.INPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        if not cls.JOB_DB_PATH.exists():
            cls.JOB_DB_PATH.write_text("{}", encoding="utf-8")


settings = Settings()
settings.ensure_dirs()
