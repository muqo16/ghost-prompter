@echo off
setlocal
chcp 65001 > nul
title Prompter Kapatiliyor...

echo Prompter kapatiliyor...
set "GHOST_SCRIPT=%~dp0main.py"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'python.exe' -or $_.Name -eq 'pythonw.exe') -and $_.CommandLine -like ('*' + $env:GHOST_SCRIPT + '*') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>&1
echo Prompter basariyla kapatildi.
timeout /t 1 >nul
exit /b 0
