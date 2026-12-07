#!/usr/bin/env bash
# إعداد بيئة gamal-tts على Linux / macOS
# الاستخدام:  ./setup.sh            (نسخة CPU)
#             ./setup.sh --cuda     (لو عندك كارت NVIDIA)
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "محتاج Python 3.10+ الأول. نزّله من python.org وبعدها شغّل السكربت تاني." >&2
  exit 1
fi

"$PY" -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate

python -m pip install --upgrade pip wheel >/dev/null

if [ "${1:-}" = "--cuda" ]; then
  echo "==> تثبيت PyTorch بنسخة CUDA 12.1"
  pip install torch --index-url https://download.pytorch.org/whl/cu121
else
  echo "==> تثبيت PyTorch بنسخة CPU"
  pip install torch --index-url https://download.pytorch.org/whl/cpu
fi

echo "==> تثبيت OmniVoice (الموديل الأساسي)"
pip install "git+https://github.com/k2-fsa/OmniVoice.git"

echo "==> تثبيت VoiceTut-TTS"
pip install voicetut-tts

echo
echo "تم. شغّل:  ./run.sh"
