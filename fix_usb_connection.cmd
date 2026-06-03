@echo off
chcp 65001 >nul
cd /d "D:\Claude_Test\momo_automation"

set "ADB=D:\Claude_Test\momo_automation\tools\adb\adb.exe"
set "DRV_DIR=D:\Claude_Test\momo_automation\tools\usb_driver"

echo ==========================================
echo   ADB USB Connection Auto-Fix Tool
echo ==========================================
echo.

:: Step 1: Restart ADB server
echo [Step 1/5] Restarting ADB server...
"%ADB%" kill-server >nul 2>&1
"%ADB%" start-server >nul 2>&1
echo Done.
echo.

:: Step 2: Check current devices
echo [Step 2/5] Checking connected devices...
"%ADB%" devices
echo.

:: Check if any device is attached
for /f "skip=1 tokens=1,2" %%a in ('"%ADB%" devices') do (
    if "%%b"=="device" (
        echo ✅ Device found: %%a
        echo.
        echo ==========================================
        echo   ADB CONNECTION IS WORKING!
        echo ==========================================
        echo.
        echo You can now run init_uiautomator2.cmd
        pause
        exit /b 0
    )
    if "%%b"=="unauthorized" (
        echo ⚠️  Device found but UNAUTHORIZED: %%a
        echo     Please check your phone screen and click "ALLOW" on the popup.
        pause
        exit /b 1
    )
    if "%%b"=="offline" (
        echo ⚠️  Device found but OFFLINE: %%a
        echo     Try unplugging and replugging the USB cable.
        pause
        exit /b 1
    )
)

echo ❌ No Android device detected via ADB.
echo.

:: Step 3: Check Windows Device Manager for unknown devices
echo [Step 3/5] Checking Windows Device Manager...
powershell.exe -NoProfile -Command "
\$unknown = Get-PnpDevice -Status 'Error' -ErrorAction SilentlyContinue | Where-Object { \$_.Name -match 'Android|ADB|Interface|Unknown|USB' }
if (\$unknown) {
    Write-Host 'Found devices with issues:'
    \$unknown | Select-Object Name, Status, InstanceId | Format-Table -AutoSize
} else {
    Write-Host 'No Android/ADB devices found in Device Manager (either not plugged in or not recognized).'
}
"
echo.

:: Step 4: Install Google USB Driver
echo [Step 4/5] Installing Google USB Driver (requires Admin)...
echo     Driver path: %DRV_DIR%
if exist "%DRV_DIR%\android_winusb.inf" (
    echo     Found driver INF. Attempting installation...
    powershell.exe -NoProfile -Command "Start-Process pnputil -ArgumentList '-i','-a','\"%DRV_DIR%\android_winusb.inf\"' -Verb runAs -Wait" >nul 2>&1
    if %errorlevel% == 0 (
        echo     Driver installation command sent.
    ) else (
        echo     Note: Driver install may need manual approval or is already present.
    )
) else (
    echo     ERROR: Driver INF not found at %DRV_DIR%
)
echo.

:: Step 5: Final check and instructions
echo [Step 5/5] Final device check...
"%ADB%" devices
echo.

for /f "skip=1 tokens=1,2" %%a in ('"%ADB%" devices') do (
    if "%%b"=="device" (
        echo ✅ SUCCESS! Device is now connected.
        pause
        exit /b 0
    )
)

echo ==========================================
echo   MANUAL STEPS REQUIRED ON YOUR PHONE
echo ==========================================
echo.
echo ADB still cannot see your phone. This is almost always
echo a phone-side or cable issue. Please do the following:
echo.
echo 1. CHANGE USB CABLE:
echo    - Many cables are CHARGE-ONLY and cannot transfer data.
echo    - Try a different USB cable (preferably the original one).
echo.
echo 2. CHANGE USB PORT:
echo    - Try a different USB port on your computer.
echo    - Avoid USB hubs; plug directly into the PC.
echo.
echo 3. ON YOUR PHONE - Change USB Mode:
echo    - Pull down the notification shade.
echo    - Look for "USB charging" or "Android System" notification.
echo    - Tap it and select "File transfer / MTP" instead of "Charge only".
echo.
echo 4. ON YOUR PHONE - Enable USB Debugging:
echo    - Settings → About phone → Tap Build Number 7 times.
echo    - Settings → System → Developer options → Turn ON "USB debugging".
echo.
echo 5. AUTHORIZE THIS COMPUTER:
echo    - When you plug in the USB cable, a popup appears:
echo      "Allow USB debugging?"
echo    - CHECK "Always allow from this computer" and tap OK.
echo    - If no popup appears, try: Revoke USB debugging authorizations
echo      (in Developer options) and replug the cable.
echo.
echo 6. BRAND-SPECIFIC SETTINGS:
echo    - XIAOMI/REDMI: Also turn ON "USB debugging (Security settings)"
echo    - OPPO/VIVO/REALME: Also turn ON "USB Installation"
echo    - HUAWEI: Also turn ON "Allow ADB debugging in charge only mode"
echo    - SAMSUNG: May need to unlock OEM in Developer options
echo.
echo 7. RESTART ADB AFTER FIXING:
echo    After doing the above, close this window and run fix_usb_connection.cmd again.
echo.
pause
