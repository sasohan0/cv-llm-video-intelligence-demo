#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r backend/requirements.txt
export USE_CELERY=false
uvicorn app.main:app --app-dir backend --reload --host 0.0.0.0 --port 8000
