@echo off
echo ========================================
echo   Voice AI Desktop Agent - Starting...
echo ========================================

echo [1/4] Starting Redis...
start "Redis" /min "C:\Program Files\Redis\redis-server.exe"
timeout /t 2 /nobreak > nul

echo [2/4] Starting PostgreSQL...
net start postgresql-x64-18 > nul 2>&1
timeout /t 2 /nobreak > nul

echo [3/4] Starting Backend...
cd /d C:\Users\g k\Desktop\voice-agent\backend
call venv\Scripts\activate.bat
start "VoiceAgent Backend" /min cmd /c "set PYTHONPATH=. && uvicorn app.main:app --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak > nul

echo [4/4] Starting Frontend...
cd /d C:\Users\g k\Desktop\voice-agent\frontend
start "VoiceAgent Frontend" /min cmd /c "npm run dev"
timeout /t 3 /nobreak > nul

echo ========================================
echo   All services started!
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo ========================================

start http://localhost:5173
pause