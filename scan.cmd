@echo off
setlocal
cd /d "%~dp0"
py -3 discover.py %*
if errorlevel 1 echo Scan failed. Check Python installation or use --root.
pause
