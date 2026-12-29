@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] .venv not found. Run build.bat first.
    pause
    exit /b 1
)

echo Starting IconForge (console mode, errors will be shown) ...
echo.
".venv\Scripts\python.exe" main.py

echo.
echo Exit code: %errorlevel%
if exist "IconForge_error.log" (
    echo.
    echo ===== IconForge_error.log =====
    type "IconForge_error.log"
)
pause