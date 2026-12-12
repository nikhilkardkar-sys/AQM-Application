@echo off
title AQM Application - Backend Server (Django)
cd /d "%~dp0backend"
echo ========================================================
echo  V.V.P. INSTITUTE OF ENGINEERING ^& TECHNOLOGY, SOLAPUR
echo  Academic Quality Monitoring (AQM) - Django Backend
echo ========================================================
echo Server starting at http://0.0.0.0:8000/
echo Press Ctrl + C to stop the server anytime.
echo ========================================================

where py >nul 2>nul
if %errorlevel% equ 0 (
    py manage.py runserver 0.0.0.0:8000
) else (
    python manage.py runserver 0.0.0.0:8000
)
pause
