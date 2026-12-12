@echo off
setlocal enabledelayedexpansion
title VVPIET AQM Portal - 1-Click Launcher
color 0b

echo ======================================================================
echo   V.V.P. INSTITUTE OF ENGINEERING ^& TECHNOLOGY, SOLAPUR
echo   Department of Computer Science ^& Engineering
echo   Academic Quality Monitoring (AQM) Android Application Launcher
echo ======================================================================
echo.

rem Detect project root folder dynamically
set "PROJECT_DIR=%~dp0"
if "%PROJECT_DIR:~-1%"=="\" set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"
cd /d "%PROJECT_DIR%"

rem Step 1: Detect Python Command
echo [Step 1/4] Checking Python installation...
set "PY_CMD="

where py >nul 2>nul
if %errorlevel% equ 0 (
    set "PY_CMD=py"
) else (
    where python >nul 2>nul
    if %errorlevel% equ 0 (
        set "PY_CMD=python"
    )
)

if "%PY_CMD%"=="" (
    color 0c
    echo.
    echo [ERROR] Python is not installed or not added to PATH!
    echo.
    echo Please install Python 3.10 or newer from https://www.python.org/
    echo IMPORTANT: Make sure to check the box "Add python.exe to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Found Python: %PY_CMD%

rem Step 2: Install / Verify Python Packages
echo.
echo [Step 2/4] Verifying required packages (Django, DRF, ReportLab, Pillow)...
%PY_CMD% -c "import django, rest_framework, reportlab, PIL" >nul 2>nul
if %errorlevel% neq 0 (
    echo Packages missing. Installing dependencies automatically from requirements.txt...
    %PY_CMD% -m pip install -r "%PROJECT_DIR%\backend\requirements.txt"
    if %errorlevel% neq 0 (
        color 0c
        echo [ERROR] Failed to install Python dependencies. Please check your internet connection.
        pause
        exit /b 1
    )
) else (
    echo All required packages are already installed.
)

rem Step 3: Run Database Migrations
echo.
echo [Step 3/4] Checking database readiness...
cd /d "%PROJECT_DIR%\backend"
%PY_CMD% manage.py migrate --noinput >nul 2>nul

rem Step 4: Start Servers
echo.
echo [Step 4/4] Starting Backend and Frontend Servers...

rem Start Backend Server on Port 8000
start "VVPIET AQM - Backend API (Port 8000)" cmd /k "title AQM Backend Server && cd /d "%PROJECT_DIR%\backend" && %PY_CMD% manage.py runserver 0.0.0.0:8000"

rem Wait 2 seconds for backend to initialize
timeout /t 2 /nobreak >nul

rem Start Frontend Server on Port 5500
start "VVPIET AQM - Frontend App (Port 5500)" cmd /k "title AQM Frontend Server && cd /d "%PROJECT_DIR%\frontend" && %PY_CMD% -m http.server 5500 --bind 0.0.0.0"

rem Wait 1 second
timeout /t 1 /nobreak >nul

rem Open default browser
echo.
echo Opening Application in your web browser...
start http://127.0.0.1:5500

echo.
echo ======================================================================
echo   AQM Application is now RUNNING!
echo   - Local PC Access: http://127.0.0.1:5500
echo   - Keep both Backend and Frontend command windows OPEN while using.
echo   - To stop the application, simply close the server windows.
echo ======================================================================
echo.
timeout /t 4 >nul
