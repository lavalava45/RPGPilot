@echo off
cd /d "%~dp0"
python build.py
if errorlevel 1 goto fail
if exist "skills\rpgpilot\PROMPT.md" (
  set "RPG_PROMPT=skills\rpgpilot\PROMPT.md"
) else (
  set "RPG_PROMPT=PROMPT.md"
)
powershell -NoProfile -Command "Set-Clipboard -Value (Get-Content -Raw -Encoding UTF8 -LiteralPath $env:RPG_PROMPT)"
if errorlevel 1 goto fail
echo Current RPGPilot prompt copied.
timeout /t 2 >nul
exit /b 0
:fail
echo Failed to copy prompt.
pause
exit /b 1
