@echo off
chcp 65001 >nul
cd /d "D:\Claude_Test\momo_automation"

set "PY=D:\Claude_Test\momo_automation\tools\python\python.exe"
set "ADB_DIR=D:\Claude_Test\momo_automation\tools\adb"

:: Add ADB to PATH for this session
set "PATH=%ADB_DIR%;%PATH%"

echo ==========================================
echo   Init uiautomator2 Phone Daemon
echo ==========================================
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

echo [Step 1/3] Checking ADB devices...
"%ADB_DIR%\adb.exe" devices
echo.

echo [Step 2/3] Checking Python packages...
"%PY%" -c "import uiautomator2; print('uiautomator2 OK')"
if %errorlevel% neq 0 (
    echo ERROR: uiautomator2 not installed. Please check tools\python environment.
    pause
    exit /b 1
)
echo.

echo [Step 3/3] Initializing uiautomator2 daemon on phone...
echo     Make sure your phone is connected and USB debugging is ON.
echo     This will install the ATX agent on your phone.
echo.
"%PY%" -m uiautomator2 init
echo.

if %errorlevel% == 0 (
    echo ==========================================
    echo   Initialization SUCCESS!
    echo ==========================================
    echo.
    echo You can now run:
    echo   - run_inspector.cmd  (to check UI)
    echo   - run_bot.cmd        (to start automation)
) else (
    echo ==========================================
    echo   Initialization FAILED
    echo ==========================================
    echo.
    echo Please check:
    echo   1. Phone is connected via USB
    echo   2. USB debugging is enabled
    echo   3. You have authorized this computer on your phone
)
echo.
pause
