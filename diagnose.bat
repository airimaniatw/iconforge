@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ==========================================
echo  IconForge diagnostics
echo ==========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [FAIL] .venv missing. Run build.bat first.
    echo.
    pause
    exit /b 1
)

echo [1/5] Python version
".venv\Scripts\python.exe" -V
echo.

echo [2/5] PySide6
".venv\Scripts\python.exe" -c "import PySide6; print('PySide6', PySide6.__version__)"
if errorlevel 1 echo [FAIL] PySide6 not installed properly.
echo.

echo [3/5] Import main.py
".venv\Scripts\python.exe" -c "import main; print('import main OK')"
if errorlevel 1 echo [FAIL] main.py has an import or syntax problem, see traceback above.
echo.

echo [4/5] Core pipeline
".venv\Scripts\python.exe" -c "import core; from PIL import Image; im=Image.new('RGBA',(256,256),(0,0,0,255)); m=core.render_tile(im); print('core OK, master size', m.size)"
if errorlevel 1 echo [FAIL] core.py problem.
echo.

echo [5/5] dist folder
if exist "dist\IconForge.exe" (
    echo [OK] dist\IconForge.exe exists
) else (
    echo [FAIL] dist\IconForge.exe missing, run build.bat again
)
echo.

echo ==========================================
echo  Copy everything above and send it back.
echo ==========================================
pause