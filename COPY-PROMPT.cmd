@echo off
cd /d "%~dp0"
python build.py
if errorlevel 1 goto fail
powershell -NoProfile -Command "Set-Clipboard -Value (Get-Content -Raw -Encoding UTF8 -LiteralPath 'skills/rpgpilot/PROMPT.md')"
if errorlevel 1 goto fail
echo Current RPGPilot prompt copied.
timeout /t 2 >nul
exit /b 0
:fail
echo Failed to copy prompt.
pause
exit /b 1
