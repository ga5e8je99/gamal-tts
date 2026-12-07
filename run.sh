#!/usr/bin/env bash
# تشغيل واجهة gamal-tts
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck disable=SC1091
. .venv/bin/activate
exec python app.py "$@"
