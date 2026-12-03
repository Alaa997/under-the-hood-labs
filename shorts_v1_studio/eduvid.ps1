# Convenience launcher for the Automated Educational Software Video Generator
$ErrorActionPreference = "Stop"
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    Write-Error "Virtual environment not found at $python. Run: python -m venv .venv && .\.venv\Scripts\pip install -r requirements.txt"
}
& $python (Join-Path $PSScriptRoot "generate.py") @args
