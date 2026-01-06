#!/usr/bin/env bat
:: Start Flask Server
:: Starts Flask in a new window

@echo off
CLS
ECHO ╔════════════════════════════════════════════════════════════════╗
ECHO ║                                                                ║
ECHO ║          🚀 Starting Flask PPTX Generator API Server           ║
ECHO ║                                                                ║
ECHO ╚════════════════════════════════════════════════════════════════╝
ECHO.

:: Navigate to worker directory
cd /d %~dp0

:: Activate virtual environment
ECHO 📦 Activating Python virtual environment...
CALL venv\Scripts\activate.bat

:: Check if dependencies are installed
ECHO 🔍 Checking dependencies...
python -c "import flask; import flask_cors; import sqlalchemy; import mysql.connector" >nul 2>&1
IF ERRORLEVEL 1 (
    ECHO ❌ Dependencies not installed!
    ECHO 📥 Installing requirements...
    pip install -r requirements.txt
)

:: Display server info
ECHO.
ECHO ✅ All dependencies ready!
ECHO.
ECHO 📡 Flask Server will be available at:
ECHO    • http://localhost:5000 (Local)
ECHO    • http://127.0.0.1:5000 (Loopback)
ECHO.
ECHO 🔍 Health Check: http://localhost:5000/health
ECHO.
ECHO ⏸️  Press Ctrl+C to stop the server
ECHO.
ECHO ════════════════════════════════════════════════════════════════
ECHO.

:: Start Flask
python app.py

PAUSE
