@echo off
setlocal

:: Sadece bu klasordeki acik GhostPrompter surecini kapat (diger Python sureclerine dokunma)
set "GHOST_SCRIPT=%~dp0main.py"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'python.exe' -or $_.Name -eq 'pythonw.exe') -and $_.CommandLine -like ('*' + $env:GHOST_SCRIPT + '*') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>&1

set "PY_EXE="

if exist "%~dp0.venv\Scripts\pythonw.exe" set "PY_EXE=%~dp0.venv\Scripts\pythonw.exe"

if not defined PY_EXE (
    if exist "C:\Python312\pythonw.exe" set "PY_EXE=C:\Python312\pythonw.exe"
)

if not defined PY_EXE (
    if exist "C:\Python311\pythonw.exe" set "PY_EXE=C:\Python311\pythonw.exe"
)

if not defined PY_EXE (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python*") do (
        if exist "%%D\pythonw.exe" set "PY_EXE=%%D\pythonw.exe"
    )
)

if not defined PY_EXE (
    where pythonw.exe >nul 2>&1
    if %ERRORLEVEL% EQU 0 set "PY_EXE=pythonw.exe"
)

if not defined PY_EXE (
    if exist "C:\Users\%USERNAME%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe" (
        set "PY_EXE=C:\Users\%USERNAME%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\pythonw.exe"
    )
)

if not defined PY_EXE (
    set "PY_EXE=python.exe"
)

start "" "%PY_EXE%" "%GHOST_SCRIPT%"
exit /b 0
