@echo off
cd /d "%~dp0"
title RaidScope
python -B server.py %*
if errorlevel 1 pause
