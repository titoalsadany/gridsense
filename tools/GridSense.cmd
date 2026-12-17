@echo off
setlocal
if not defined GRIDSENSE_REVIEWER set "GRIDSENSE_REVIEWER=local"
cd /d "%~dp0.."
set "PYTHONPATH=src"
.venv\Scripts\python.exe -m gridsense.dashboard --open
if errorlevel 1 pause
