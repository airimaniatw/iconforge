@echo off
setlocal
cd /d "%~dp0"

rem ============================================================
rem  IconForge - Pack source archive
rem  Output: D:\[Dld]\iconforge\iconforge-source.7z
rem  Requires: 7-Zip installed (7z.exe) or WinRAR (rar.exe)
rem ============================================================

set "OUTDIR=D:\[Dld]\iconforge"
set "OUTFILE=%OUTDIR%\iconforge-source.7z"

if not exist "%OUTDIR%" mkdir "%OUTDIR%"

set "SEVENZ="
if exist "%ProgramFiles%\7-Zip\7z.exe" set "SEVENZ=%ProgramFiles%\7-Zip\7z.exe"
if not defined SEVENZ if exist "%ProgramFiles(x86)%\7-Zip\7z.exe" set "SEVENZ=%ProgramFiles(x86)%\7-Zip\7z.exe"
if not defined SEVENZ (
    where 7z >nul 2>nul
    if not errorlevel 1 set "SEVENZ=7z"
)

if not defined SEVENZ (
    echo [ERROR] 7-Zip not found. Install it or add 7z.exe to PATH.
    echo Download: https://www.7-zip.org/
    pause
    exit /b 1
)

echo Packing source to %OUTFILE% ...
"%SEVENZ%" a -t7z -mx=9 "%OUTFILE%" "*.py" "*.bat" "*.md" "*.txt" "*.ico" "*.png" "LICENSE" -xr!__pycache__ -xr!dist -xr!build -xr!.venv -x!IconForge_error.log -y

if errorlevel 1 (
    echo [ERROR] Pack failed.
    pause
    exit /b 1
)

echo.
echo Done: %OUTFILE%
pause