@echo off
REM FloatChat Startup Script for Windows
REM Starts both backend and frontend servers

echo.
echo 🚀 FloatChat - Starting All Services
echo =====================================
echo.

REM Get the script directory
cd /d "%~dp0"

REM Kill any existing Python processes
echo Cleaning up old processes...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo.
echo Starting Backend Server (Port 8000)...
start /B cmd /c "cd backend && venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak >nul

echo ✓ Backend started

echo.
echo Starting Frontend Server (Port 8501)...
start /B cmd /c "cd frontend && venv\Scripts\python.exe -m streamlit run app.py --server.port 8501 --server.fileWatcherType none"

echo.
echo =====================================
echo ✓ All services started!
echo.
echo 📱 Frontend: http://localhost:8501
echo 🔧 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit this window...
pause >nul
