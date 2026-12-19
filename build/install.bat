@echo off
REM ============================================================
REM  HW Monitor Bar - installer entry (run by iexpress SFX)
REM  Copies files to %LOCALAPPDATA%\HWMonitor and registers autostart.
REM  All paths use environment vars - works for any user, no admin needed.
REM ============================================================
setlocal
set "DEST=%LOCALAPPDATA%\HWMonitor"
set "START=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"

echo.
echo   HW Monitor Bar - Install
echo   ----------------------------------------
echo   Author :qingke-tongxin-du (qingke communication - Du)
echo   Thanks :workbuddy-Hy4 flash
echo   ----------------------------------------
echo.

if not exist "%DEST%" mkdir "%DEST%"
if not exist "%DEST%\logs" mkdir "%DEST%\logs"

REM Copy all runtime files from the SFX extraction folder (current dir) to DEST
xcopy /E /Y /Q "*.*" "%DEST%\" >NUL

REM Install autostart entry by copying the prepared template
copy /Y "autostart.bat" "%START%\HWMonitor.bat" >NUL

echo   Installed to : %DEST%
echo   Autostart    : %START%\HWMonitor.bat
echo.
echo   Starting HW Monitor Bar ...
start "" "%DEST%\LibreHardwareMonitor.exe"
timeout /t 3 /nobreak >NUL
start "" "%DEST%\hw_logger.exe"
start "" "%DEST%\hw_float.exe"

echo.
echo   Done! Check the top of your desktop for the temperature bar.
echo   Tray icon: double-click = show/hide, right-click = menu.
echo.
timeout /t 8 /nobreak >NUL
endlocal
