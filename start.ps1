# Start Levian Downloader (Primary universalDownloader + Backup F2 FastAPI)
$ErrorActionPreference = "Stop"

Write-Host "Starting Levian Primary Engine (universalDownloader) on http://127.0.0.1:3000 ..."
$primary = Start-Process -FilePath "node" `
  -ArgumentList "index.js" `
  -WorkingDirectory "$PSScriptRoot\engines\universal_downloader" `
  -PassThru

try {
  Write-Host "Starting Levian Downloader (FastAPI + F2 Backup) on http://127.0.0.1:8000 ..."
  & "$PSScriptRoot\.venv\Scripts\uvicorn.exe" backend.main:app --host 0.0.0.0 --port 8000
} finally {
  if ($primary -and -not $primary.HasExited) {
    Stop-Process -Id $primary.Id -Force
  }
}
