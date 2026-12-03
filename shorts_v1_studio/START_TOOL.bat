@echo off
setlocal
cd /d "%~dp0"

set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%~dp0.venv\Scripts\python.exe"

:: Check if server is already running
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/api/status' -TimeoutSec 1 | Out-Null; exit 0 } catch { exit 1 }"
if %errorlevel%==0 (
    start "" "http://127.0.0.1:8765"
    exit /b 0
)

:: Start EduVid Studio cleanly in background
start "" /b "%PYW%" "%~dp0studio\server.py"

:: Wait briefly until ready, then open browser
powershell -NoProfile -Command "for ($i=0; $i -lt 20; $i++) { try { Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8765/api/status' -TimeoutSec 1 | Out-Null; break } catch { Start-Sleep -Milliseconds 300 } }"
start "" "http://127.0.0.1:8765"
exit /b 0
