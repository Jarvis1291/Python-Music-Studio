@echo off
title DEV//MUSIC Studio Pro
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
    py -3 DEV_MUSIC_Studio_Pro.py
) else (
    python DEV_MUSIC_Studio_Pro.py
)
if errorlevel 1 pause
