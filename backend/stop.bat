@echo off
echo Stopping Voice Agent services...

taskkill /f /im uvicorn.exe > nul 2>&1
taskkill /f /fi "WINDOWTITLE eq VoiceAgent*" > nul 2>&1

echo All services stopped.
pause