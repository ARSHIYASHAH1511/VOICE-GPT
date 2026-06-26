@echo off
TITLE AI Voice Agent Platform (Unified Setup)

echo ====================================================
echo Starting AI Voice Agent Hackathon Workspace...
echo ====================================================

:: Remove trailing slash from %~dp0
set BASE_DIR=%~dp0
if %BASE_DIR:~-1%==\ set BASE_DIR=%BASE_DIR:~0,-1%

set PYTHON_EXE="%BASE_DIR%\.venv\Scripts\python.exe"
set UVICORN_EXE="%BASE_DIR%\.venv\Scripts\uvicorn.exe"

echo [1/3] Starting Context Service on Port 3002...
start cmd /k "TITLE Context Service API (Port 3002) && cd context-service && %UVICORN_EXE% main:app --port 3002"

echo [2/3] Starting Voice Agent on Port 3001...
:: We cd into src so that all internal imports (like `from session import CallSession`) resolve perfectly.
start cmd /k "TITLE Voice Call Agent (Port 3001) && cd call-agent\src && %UVICORN_EXE% main:app --port 3001"

echo [3/3] Starting React Frontend on Port 8000...
start cmd /k "TITLE Frontend (Port 8000) && cd frontend_static && %PYTHON_EXE% -m http.server 8000"

echo.
echo ====================================================
echo SUCCESS: All services have been launched!
echo ====================================================
echo.
echo Please close any OLD terminal windows that might be occupying the ports!
echo Open your browser to: http://localhost:8000
echo.
pause
