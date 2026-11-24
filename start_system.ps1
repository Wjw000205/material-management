$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$logs = Join-Path $root "artifacts\logs"

New-Item -ItemType Directory -Force -Path $logs | Out-Null

Write-Host "Starting backend on http://127.0.0.1:8000"
Start-Process -FilePath "python" `
  -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000") `
  -WorkingDirectory $backend `
  -RedirectStandardOutput (Join-Path $logs "backend.out.log") `
  -RedirectStandardError (Join-Path $logs "backend.err.log") `
  -WindowStyle Hidden

Start-Sleep -Seconds 2

Write-Host "Starting frontend on http://127.0.0.1:5173"
Start-Process -FilePath $env:ComSpec `
  -ArgumentList @("/c", "npm run dev -- --host 127.0.0.1 --port 5173") `
  -WorkingDirectory $frontend `
  -RedirectStandardOutput (Join-Path $logs "frontend.out.log") `
  -RedirectStandardError (Join-Path $logs "frontend.err.log") `
  -WindowStyle Hidden

Start-Sleep -Seconds 5

$backendStatus = (Invoke-WebRequest -Uri "http://127.0.0.1:8000/system/health" -UseBasicParsing).StatusCode
$frontendStatus = (Invoke-WebRequest -Uri "http://127.0.0.1:5173" -UseBasicParsing).StatusCode

Write-Host "Backend status: $backendStatus"
Write-Host "Frontend status: $frontendStatus"
Write-Host "Open http://127.0.0.1:5173"
