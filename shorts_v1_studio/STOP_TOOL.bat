@echo off
setlocal
cd /d "%~dp0"

:: Try graceful shutdown via API first
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Method Post -Uri 'http://127.0.0.1:8765/api/shutdown' -TimeoutSec 2 | Out-Null } catch {}"

:: Also terminate tracked PID if still running
if exist "%~dp0studio\.server.pid" (
    set /p SPID=<"%~dp0studio\.server.pid"
    taskkill /F /T /PID %SPID% >nul 2>&1
    del /f /q "%~dp0studio\.server.pid" >nul 2>&1
)

echo EduVid Studio has been stopped.
timeout /t 2 /nobreak >nul
exit /b 0
