@echo off
echo.
echo ========================================
echo   EduMind AI Tutoring System Launcher
echo ========================================
echo.
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found! Checking dependencies...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install packages
        echo Try running: pip install Flask
        pause
        exit /b 1
    )
)

echo.
echo Starting EduMind AI Tutoring System...
echo.
echo ========================================
echo   DEMO ACCOUNTS (password: password)
echo ========================================
echo   Student: student1  (Aarav Sharma)
echo   Teacher: teacher1 (Prof. Meera Rao)
echo   Parent:  parent1  (Neha Sharma)
echo   Admin:   admin    (System Administrator)
echo ========================================
echo.
echo Opening browser to http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

start http://localhost:5000
python app.py

pause
