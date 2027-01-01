# Start backend + dashboard without an AI assistant.
# Run from the project folder:  .\START-EVERYTHING.ps1

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
if (-not $Root) { $Root = Get-Location }

Write-Host ""
Write-Host "MetroCheck - starting API and dashboard"
Write-Host "Project: $Root"
Write-Host ""

$backendScript = Join-Path $Root "start-backend.ps1"
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", $backendScript
)

Write-Host "Waiting for API on http://127.0.0.1:5000/api/health ..."
$ok = $false
for ($i = 1; $i -le 40; $i++) {
    Start-Sleep -Seconds 2
    try {
        $h = Invoke-RestMethod "http://127.0.0.1:5000/api/health" -TimeoutSec 2
        if ($h.ok) {
            $ok = $true
            Write-Host ""
            Write-Host "API is up."
            Write-Host ("  ner_available   = " + $h.ner_available)
            Write-Host ("  extractor_mode  = " + $h.extractor_mode)
            if (-not $h.ner_available) {
                Write-Host "  Note: NER weights are optional. Hybrid mode uses regex until model.safetensors is present."
            }
            break
        }
    } catch {
        Write-Host ("  try " + $i + "/40 ...")
    }
}
if (-not $ok) {
    Write-Host "API did not start. Check the backend PowerShell window."
    Write-Host "Typical fix: cd backend; py -3 -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt"
    exit 1
}

$frontendScript = Join-Path $Root "start-frontend.ps1"
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-ExecutionPolicy", "Bypass",
    "-File", $frontendScript
)

Write-Host "Waiting for dashboard on http://127.0.0.1:5173/ ..."
$ui = $false
for ($i = 1; $i -le 30; $i++) {
    Start-Sleep -Seconds 2
    try {
        $r = Invoke-WebRequest "http://127.0.0.1:5173/" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { $ui = $true; break }
    } catch {
        Write-Host ("  try " + $i + "/30 ...")
    }
}

Write-Host ""
if ($ui) {
    Write-Host "Dashboard is up."
} else {
    Write-Host "Dashboard not answering yet. Check the frontend window (npm install may still be running)."
}

Write-Host ""
Write-Host "Open these in a browser:"
Write-Host "  Dashboard  http://127.0.0.1:5173/"
Write-Host "  DemoMart   http://127.0.0.1:5000/demo/"
Write-Host "  Health     http://127.0.0.1:5000/api/health"
Write-Host ""
Write-Host "Leave both PowerShell windows open. Closing them stops the site."
Write-Host ""
