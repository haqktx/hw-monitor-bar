@echo off
REM ============================================================
REM  HW Monitor Bar - uninstaller
REM  Stops processes, removes autostart entry and install folder.
REM ============================================================
setlocal
set "DEST=%LOCALAPPDATA%\HWMonitor"
set "START=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"

echo.
echo   HW Monitor Bar - Uninstall
echo.

taskkill /IM hw_float.exe /F >NUL 2>&1
taskkill /IM hw_logger.exe /F >NUL 2>&1
taskkill /IM LibreHardwareMonitor.exe /F >NUL 2>&1

if exist "%START%\HWMonitor.bat" del /F /Q "%START%\HWMonitor.bat" >NUL
if exist "%START%\HWMonitor.bat.disabled" del /F /Q "%START%\HWMonitor.bat.disabled" >NUL

reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\HWMonitorBar" /F >NUL 2>&1

if exist "%DEST%" (
  rmdir /S /Q "%DEST%" >NUL 2>&1
)

echo   Uninstalled. Autostart entry and files removed.
echo   (CSV logs were inside the install folder and are removed too.)
echo.
timeout /t 5 /nobreak >NUL
endlocal
