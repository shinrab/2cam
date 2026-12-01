# Python 3.12 Virtual Environment Setup Script for PowerShell (LF-safe, ASCII-only)

Write-Host "=== Python 3.12 Virtual Environment Setup (PowerShell) ==="

if (Test-Path ".venv") {
    Write-Host "Removing existing .venv..."
    Remove-Item -Recurse -Force ".venv"
}

function Test-PythonVersion {
    param(
        [string]$Exe,
        [string[]]$ExtraArgs = @()
    )
    if (-not (Get-Command $Exe -ErrorAction SilentlyContinue)) {
        return $false
    }
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "SilentlyContinue"
    & $Exe @ExtraArgs -c "import sys; sys.exit(0 if (sys.version_info.major == 3 and 10 <= sys.version_info.minor <= 12) else 1)" 2>$null | Out-Null
    $code = $LASTEXITCODE
    $ErrorActionPreference = $prev
    return ($code -eq 0)
}

$created = $false

# 1. Try py -3.12 / py -3.11 / py -3.10
foreach ($ver in @("-3.12", "-3.11", "-3.10")) {
    if (Test-PythonVersion -Exe "py" -ExtraArgs @($ver)) {
        Write-Host "Creating .venv using py $ver..."
        & py $ver -m venv .venv
        if ($LASTEXITCODE -eq 0) {
            $created = $true
            break
        }
    }
}

# 2. Fallback to default python (3.10 - 3.12)
if (-not $created -and (Test-PythonVersion -Exe "python")) {
    Write-Host "Creating .venv using default python..."
    & python -m venv .venv
    if ($LASTEXITCODE -eq 0) {
        $created = $true
    }
}

if (-not $created) {
    Write-Host "==============================================================" -ForegroundColor Red
    Write-Host "[ERROR] Python 3.12 (or 3.10 - 3.11) was not found." -ForegroundColor Red
    Write-Host "Please install Python 3.12 from https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "==============================================================" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Virtual environment created successfully! ===" -ForegroundColor Green
Write-Host "Run the following commands to activate and install packages:"
Write-Host "  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass"
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  .\install.ps1"
