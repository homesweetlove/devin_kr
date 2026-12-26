@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 exit /b 1
where py >nul 2>&1
if errorlevel 1 (
    python core_scan.py %*
) else (
    py -3 core_scan.py %*
)
set "scan_status=%errorlevel%"
if not "%scan_status%"=="0" echo Core scan failed. Check the message above or use --root.
pause
exit /b %scan_status%
