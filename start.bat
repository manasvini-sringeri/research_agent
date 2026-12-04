@echo off
echo ============================================================
echo   Research Agent — Starting Services
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.9+
    pause
    exit /b 1
)

REM Install dependencies if needed
echo [1/3] Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo [2/3] Starting Flask API on http://localhost:5001 ...
start "Research Agent - Flask API" cmd /k "python app.py"

echo Waiting for Flask to start...
timeout /t 3 /nobreak >nul

echo.
echo [3/3] Starting Streamlit UI on http://localhost:8501 ...
start "Research Agent - Streamlit UI" cmd /k "streamlit run streamlit_app.py --server.port 8501 --server.headless false"

echo.
echo ============================================================
echo   Research Agent is running!
echo   Flask API:    http://localhost:5001
echo   Streamlit UI: http://localhost:8501
echo ============================================================
echo.
pause
