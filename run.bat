@echo off
echo ========================================
echo    Snake Multiplayer - Running
echo ========================================
echo.
echo Starting the game...
python snake_multiplayer.py
if errorlevel 1 (
    echo.
    echo ERROR: Could not run the game
    echo Make sure you have installed dependencies with: install.bat
    pause
) 