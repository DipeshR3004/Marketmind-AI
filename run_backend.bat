@echo off
setlocal
echo ==========================================
echo   MarketMind AI - Unified Startup
echo ==========================================

echo [1] Start in NORMAL MODE (Real Data)
echo [2] Start in DEMO MODE (Mock Data - No Rate Limits)
set /p mode="Select Mode (1/2): "

if "%mode%"=="2" (
    set DEMO_MODE=True
    echo DEMO MODE ENABLED.
) else (
    set DEMO_MODE=False
    echo NORMAL MODE ENABLED.
)

cd backend
echo Checking for Python virtual environment...
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo.
echo Starting Backend on Port 8001...
echo (AI models will load in background)
python -m uvicorn main:app --host 127.0.0.1 --port 8001

echo.
pause
