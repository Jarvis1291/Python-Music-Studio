@echo off
title Python Music Studio
cd /d "%~dp0"

if not exist "music_studio.py" (
    echo ERROR: music_studio.py was not found!
    pause
    exit /b 1
)

where py >nul 2>&1
if not errorlevel 1 (
    py -3 music_studio.py
) else (
    python music_studio.py
)

if errorlevel 1 pause
