@echo off
setlocal
title Student Performance and Attendance Analytic System
cd /d "%~dp0"

echo ==================================================
echo  Student Performance and Attendance Analytic System
echo ==================================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: Python was not found.
    echo Install Python 3.10 or newer from https://www.python.org/downloads/
    echo During installation, enable "Add Python to PATH".
    pause
    exit /b 1
)

if not exist "venv\Scripts\python.exe" (
    echo [1/3] Creating project environment...
    python -m venv venv
    if errorlevel 1 goto failed
)

echo [2/3] Installing / checking required packages...
"venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failed
"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed

echo [3/3] Starting the application...
"venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto failed
goto end

:failed
echo.
echo Something went wrong. Check the error above and ensure internet access is available.
pause
exit /b 1

:end
pause
