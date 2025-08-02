@echo off
echo ========================================
echo    Snake Multiplayer - Installer
echo ========================================
echo.
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)
echo Python found!
echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Could not install dependencies
    pause
    exit /b 1
)
echo.
echo ========================================
echo    Installation completed!
echo ========================================
echo.
echo To run the game:
echo   python snake_multiplayer.py
echo.
echo Or simply run: run.bat
echo.
pause 