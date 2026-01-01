Write-Host "FloatChat - Starting All Services" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPath = Join-Path $scriptDir "venv\Scripts"

# Kill any existing Python processes
Write-Host "Cleaning up old processes..." -ForegroundColor Yellow
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

Write-Host ""
Write-Host "Starting Backend Server (Port 8000)..." -ForegroundColor Cyan
$env:ENABLE_LLM = "True"
$env:LLM_PROVIDER = "gemini"
$env:LLM_API_KEY = "AIzaSyA4o93uf1OSFmHNJJoJkA4qiXlNqHF7Y4I"
$env:LLM_MODEL = "gemini-flash-latest"

$backendProcess = Start-Process -FilePath "$venvPath\python.exe" `
    -ArgumentList "-m uvicorn main:app --host 0.0.0.0 --port 8000" `
    -WorkingDirectory "$scriptDir\backend" `
    -NoNewWindow `
    -PassThru

Write-Host "Backend started (PID: $($backendProcess.Id))" -ForegroundColor Green
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "Starting Frontend Server (Port 8501)..." -ForegroundColor Cyan
$frontendProcess = Start-Process -FilePath "$venvPath\python.exe" `
    -ArgumentList "-m streamlit run app.py --server.port 8501 --server.fileWatcherType none --server.headless true" `
    -WorkingDirectory "$scriptDir\frontend" `
    -NoNewWindow `
    -PassThru


Write-Host ""
Write-Host "Starting Database Viewer (Port 8502)..." -ForegroundColor Cyan
$dbViewerProcess = Start-Process -FilePath "$venvPath\python.exe" `
    -ArgumentList "-m streamlit run database_viewer.py --server.port 8502 --server.fileWatcherType none --server.headless true" `
    -WorkingDirectory "$scriptDir" `
    -NoNewWindow `
    -PassThru

Write-Host "Database Viewer started (PID: $($dbViewerProcess.Id))" -ForegroundColor Green

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "All services started!" -ForegroundColor Green
Write-Host ""
Write-Host "Frontend: http://localhost:8501" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Database Viewer: http://localhost:8502" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "🤖 Chatbot: Check Backend Logs for Mode" -ForegroundColor Yellow
Write-Host ""
Write-Host "Frontend/DB Viewer will NOT open automatically (Headless Mode)" -ForegroundColor Yellow
Write-Host "Open http://localhost:8501 and http://localhost:8502 in your browser manually" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host ""

# Wait for processes
Wait-Process -Id $backendProcess.Id, $frontendProcess.Id, $dbViewerProcess.Id

Write-Host ""
Write-Host "Services stopped." -ForegroundColor Yellow
