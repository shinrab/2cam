# Dependency & Model Setup Script for PowerShell (LF-safe, ASCII-only)

Write-Host "=== Dependency & Model Setup (PowerShell) ==="

if (-not (Get-Command "python" -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] python command not found. Activate .venv first." -ForegroundColor Red
    exit 1
}

& python -c "import sys; sys.exit(0 if (sys.version_info.major == 3 and 10 <= sys.version_info.minor <= 12) else 1)"
if ($LASTEXITCODE -ne 0) {
    Write-Host "==============================================================" -ForegroundColor Red
    Write-Host "[ERROR] Python 3.10 - 3.12 is required." -ForegroundColor Red
    Write-Host "Please run .\create_venv.ps1 and activate .venv first." -ForegroundColor Red
    Write-Host "==============================================================" -ForegroundColor Red
    exit 1
}

Write-Host "[1/3] Upgrading pip..."
& python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[2/3] Installing packages from requirements.txt..."
& pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[3/3] Downloading model files..."
& python download_models.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "=== Setup completed successfully! ===" -ForegroundColor Green
