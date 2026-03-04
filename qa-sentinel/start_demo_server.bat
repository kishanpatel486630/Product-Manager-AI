@echo off
echo.
echo  ============================================
echo    QA-Sentinel Demo Server
echo    Runs on http://localhost:8001
echo  ============================================
echo.

:: Check if already running
curl -s http://localhost:8001/health > nul 2>&1
if %errorlevel% == 0 (
    echo  [OK] QA-Sentinel is already running on port 8001
    echo  Open http://localhost:8001/docs to explore the API
    pause
    exit /b 0
)

echo  Starting QA-Sentinel on port 8001...
echo.

"d:\Ai-PM\backend\venv\Scripts\python.exe" "d:\Ai-PM\qa-sentinel\demo_server.py"

pause
