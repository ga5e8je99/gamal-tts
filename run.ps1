# تشغيل واجهة gamal-tts على Windows
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
& .\.venv\Scripts\Activate.ps1
python app.py @args
