# Start the Flask API from this repo (Windows).
# Prefer a local backend\.venv, then fall back to system Python.

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
if (-not $Root) { $Root = Get-Location }

Set-Location (Join-Path $Root "backend")

$localVenv = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (Test-Path $localVenv) {
    Write-Host "Using local venv: $localVenv"
    & $localVenv run.py
} else {
    Write-Host "No backend\.venv found — using py -3. Create one with: py -3 -m venv .venv"
    py -3 run.py
}
