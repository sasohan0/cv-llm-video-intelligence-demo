#!/usr/bin/env bash
set -euo pipefail
FILE_PATH=${1:-sample.jpg}
curl -X POST "http://localhost:8000/api/jobs" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@${FILE_PATH}"
