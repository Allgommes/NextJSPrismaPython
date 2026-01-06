@echo off
REM Setup script for PPTX AI Generator (Windows)
REM Run this script to setup the entire project

echo.
echo ========================================
echo 🚀 PPTX AI Generator - Setup Script
echo ========================================
echo.

setlocal enabledelayedexpansion

REM Step 1: Setup MySQL via Docker
echo [Step 1] Starting MySQL via Docker...
cd infra
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERROR: Failed to start MySQL. Make sure Docker is running.
    pause
    exit /b 1
)
echo ✓ MySQL container started
echo Waiting for MySQL to be ready... (10 seconds)
timeout /t 10 /nobreak

REM Step 2: Setup Next.js Frontend
echo.
echo [Step 2] Setting up Next.js Frontend...
cd ..\web

if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
    echo ✓ Dependencies installed
)

echo Running Prisma migrations...
call npx prisma db push --skip-generate
echo ✓ Prisma migrations completed

echo Generating Prisma client...
call npx prisma generate
echo ✓ Prisma client generated

REM Step 3: Setup Flask Backend
echo.
echo [Step 3] Setting up Flask Backend...
cd ..\worker

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt
echo ✓ Python dependencies installed

if not exist "presentations" (
    mkdir presentations
    echo ✓ Presentations directory created
)

echo Initializing database...
python -c "from database import init_db; init_db()"
echo ✓ Database initialized

REM Step 4: Summary
echo.
echo ========================================
echo ✓ Setup completed successfully!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. Start MySQL (if not already running):
echo    cd infra
echo    docker-compose up -d
echo.
echo 2. Start Flask backend (in a new terminal):
echo    cd worker
echo    venv\Scripts\activate.bat
echo    python app.py
echo.
echo 3. Start Next.js frontend (in another new terminal):
echo    cd web
echo    npm run dev
echo.
echo 4. Access the application:
echo    Frontend: http://localhost:3000
echo    Flask API: http://localhost:5000
echo    Health: http://localhost:3000/api/health
echo.
echo Documentation: See README.md for detailed information
echo.
pause
