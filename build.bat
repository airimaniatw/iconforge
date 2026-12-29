@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

echo ==========================================
echo   IconForge - Build standalone exe
echo ==========================================
echo.

set "PY="
where python >nul 2>nul
if not errorlevel 1 set "PY=python"
if not defined PY (
    where py >nul 2>nul
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    echo [ERROR] Python not found.
    echo Install Python 3.9 or newer and tick "Add python.exe to PATH".
    echo Download: https://www.python.org/downloads/windows/
    echo.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating virtual environment ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [1/4] Virtual environment already exists, skipping.
)

set "VPY=.venv\Scripts\python.exe"

echo [2/4] Installing dependencies ...
"%VPY%" -m pip install --upgrade pip -q
"%VPY%" -m pip install -q -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [ERROR] Dependency install failed. Retry with a mirror:
    echo   "%VPY%" -m pip install -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
    echo.
    pause
    exit /b 1
)

echo [3/4] Building exe ...
if exist "app.ico" (
    "%VPY%" -m PyInstaller --noconfirm --onefile --windowed --name IconForge --icon app.ico --clean main.py
) else (
    "%VPY%" -m PyInstaller --noconfirm --onefile --windowed --name IconForge --clean main.py
)
if errorlevel 1 (
    echo [ERROR] Build failed. See the messages above.
    echo.
    pause
    exit /b 1
)

echo [4/4] Done.
echo.
echo Output: %~dp0dist\IconForge.exe
echo Copy that exe to any folder and double-click it. No installation needed.
echo.
pause