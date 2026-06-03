@echo off
chcp 65001 >nul
cd /d "D:\Claude_Test\momo_automation"

set "PY=D:\Claude_Test\momo_automation\tools\python\python.exe"
set "ADB_DIR=D:\Claude_Test\momo_automation\tools\adb"

:: Add ADB to PATH for this session
set "PATH=%ADB_DIR%;%PATH%"

echo ==========================================
echo   Momo Inspector - UI Diagnostic Tool
echo ==========================================
echo.
echo [Python] %PY%
echo [ADB]    %ADB_DIR%
echo.

:: Verify Python exists
if not exist "%PY%" (
    echo ERROR: Python not found at %PY%
    pause
    exit /b 1
)

:: Verify ADB exists
if not exist "%ADB_DIR%\adb.exe" (
    echo ERROR: ADB not found at %ADB_DIR%\adb.exe
    pause
    exit /b 1
)

echo [Environment OK]
echo.
echo [Tip] Make sure phone is connected and USB debugging is ON.
echo [Tip] Manually open MomoMemo app and go to "Cloud Wordbook" first.
echo.
pause

echo.
echo [Running momo_inspector.py ...]
"%PY%" momo_inspector.py
echo.
echo [Done. Check screenshot and XML files in this folder.]
pause
