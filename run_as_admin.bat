@echo off
:: Batch script to run Home Automation System as Administrator
:: This script will request admin privileges if not already running as admin

:: Check for admin privileges
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Running as Administrator...
    goto :run_app
) else (
    echo Requesting Administrator privileges...
    :: Re-run the script as admin
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:run_app
:: Change to script directory
cd /d "%~dp0"

:: Check if Python is available
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo Starting Home Automation System...
    python application\home_automation_app.py
) else (
    echo Python is not found in PATH. Please install Python or add it to PATH.
    echo.
    pause
    exit /b 1
)

:: Keep window open if error occurs
if %errorLevel% neq 0 (
    echo.
    echo Application exited with error code %errorLevel%
    pause
)

