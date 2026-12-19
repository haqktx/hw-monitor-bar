@echo off
REM HW Monitor Bar autostart - installed into Startup folder
REM %LOCALAPPDATA% expands at runtime, no hardcoded user path needed.
set "ROOT=%LOCALAPPDATA%\HWMonitor"

tasklist /FI "IMAGENAME eq LibreHardwareMonitor.exe" 2>NUL | find /I "LibreHardwareMonitor.exe" >NUL
if errorlevel 1 start "" /min "%ROOT%\LibreHardwareMonitor.exe"
timeout /t 3 /nobreak >NUL
start "" "%ROOT%\hw_logger.exe"
start "" "%ROOT%\hw_float.exe"
exit /b 0
