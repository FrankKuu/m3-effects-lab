@echo off
cd /d "%~dp0"
if exist "dist\M3EffectsLab\M3EffectsLab.exe" (
  start "" "dist\M3EffectsLab\M3EffectsLab.exe" %*
) else (
  python -B launcher.py %*
)
