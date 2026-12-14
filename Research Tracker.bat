@echo off
rem Start the Research Tracker desktop app.
cd /d "%~dp0tracker"
start "" pythonw app.py
if errorlevel 1 python app.py
