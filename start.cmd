@echo off
setlocal DisableDelayedExpansion
set "interactive="
set "action="
if /i "%~1"=="--install" set "action=--install-extension"
if /i "%~1"=="--remove" set "action=--uninstall-extension"
if not "%~1"=="" if not defined action goto usage
if defined action goto find

set "interactive=1"
echo.
echo Devin KR - Korean language pack
echo.
echo [1] Install Korean language pack
echo [2] Remove Korean language pack
echo [3] Exit
choice /c 123 /n /m "Select an option: "
if errorlevel 3 exit /b 0
if errorlevel 2 (
    set "action=--uninstall-extension"
) else (
    set "action=--install-extension"
)

:find
set "cli="
set "root="
if not "%~2"=="" (
    set "root=%~2"
    call :findCli
    goto found
)
for %%R in (
    "%LOCALAPPDATA%\Programs\Devin"
    "%LOCALAPPDATA%\Programs\Devin Desktop"
    "%LOCALAPPDATA%\Devin"
    "%ProgramFiles%\Devin"
    "%ProgramFiles%\Devin Desktop"
    "%ProgramFiles(x86)%\Devin"
) do (
    if not defined cli (
        set "root=%%~R"
        call :findCli
    )
)

:found
if not defined cli (
    echo.
    echo Could not find the Devin command-line tool.
    echo Open Devin Desktop, select Extensions, and search for:
    echo Microsoft Korean Language Pack
    set "result=1"
    goto finish
)

echo.
echo Running the installed Devin CLI...
set "DEVIN_KR_CLI=%cli%"
set "DEVIN_KR_ACTION=%action%"
rem The installed CLI is invoked with fixed arguments; user paths are not code.
powershell.exe -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $p=$env:DEVIN_KR_CLI; if($p -match '[&|<>^%%!\x22\r\n]'){Write-Error 'Unsafe CLI path'; exit 1}; & $p $env:DEVIN_KR_ACTION 'MS-CEINTL.vscode-language-pack-ko'; exit $LASTEXITCODE"
set "result=%errorlevel%"
if not "%result%"=="0" (
    echo Language pack operation failed. See the CLI output above.
    goto finish
)
if "%action%"=="--install-extension" (
    echo Language pack installed.
    echo Open Devin Desktop, press Ctrl+Shift+P, choose Configure Display Language.
    echo Select Korean or ko and restart Devin Desktop.
) else (
    echo Language pack removed. Restart Devin Desktop.
)
goto finish

:findCli
if not exist "%root%\resources\app\product.json" exit /b 0
if exist "%root%\bin\devin-desktop.cmd" set "cli=%root%\bin\devin-desktop.cmd"
if not defined cli if exist "%root%\resources\app\bin\devin-desktop.cmd" set "cli=%root%\resources\app\bin\devin-desktop.cmd"
if not defined cli if exist "%root%\bin\devin.cmd" set "cli=%root%\bin\devin.cmd"
if not defined cli if exist "%root%\bin\code.cmd" set "cli=%root%\bin\code.cmd"
if not defined cli if exist "%root%\resources\app\bin\devin.cmd" set "cli=%root%\resources\app\bin\devin.cmd"
if not defined cli if exist "%root%\resources\app\bin\code.cmd" set "cli=%root%\resources\app\bin\code.cmd"
exit /b 0

:usage
echo Usage: start.cmd [--install or --remove] [Devin installation folder]
exit /b 2

:finish
if defined interactive pause
exit /b %result%
