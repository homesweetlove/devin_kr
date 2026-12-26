@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 exit /b 1
where py >nul 2>&1
if errorlevel 1 (
    python discover.py %*
) else (
    py -3 discover.py %*
)
set "scan_status=%errorlevel%"
if not "%scan_status%"=="0" echo Scan failed. Check Python installation or use --root.
pause
exit /b %scan_status%
