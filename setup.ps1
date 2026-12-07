# إعداد بيئة gamal-tts على Windows (PowerShell)
# الاستخدام:  .\setup.ps1            (نسخة CPU)
#             .\setup.ps1 -Cuda      (لو عندك كارت NVIDIA)
param([switch]$Cuda)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

python -m venv .venv
& .\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip wheel

if ($Cuda) {
    Write-Host "==> PyTorch CUDA 12.1"
    pip install torch --index-url https://download.pytorch.org/whl/cu121
} else {
    Write-Host "==> PyTorch CPU"
    pip install torch --index-url https://download.pytorch.org/whl/cpu
}

Write-Host "==> OmniVoice"
pip install "git+https://github.com/k2-fsa/OmniVoice.git"

Write-Host "==> VoiceTut-TTS"
pip install voicetut-tts

Write-Host ""
Write-Host "تم. شغّل:  .\run.ps1"
