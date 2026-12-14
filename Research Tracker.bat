@echo off
rem Start the Research Tracker on Windows.
rem   No options: desktop window if pywebview is installed, otherwise the default browser.
rem   With options (e.g. --lan): runs in this console so you can read what it prints.
cd /d "%~dp0tracker"

if not "%~1"=="" goto console
where pythonw >nul 2>nul && (start "" pythonw app.py & exit /b)
where pyw >nul 2>nul && (start "" pyw -3 app.py & exit /b)

:console
where python >nul 2>nul && (python app.py %* & goto end)
where py >nul 2>nul && (py -3 app.py %* & goto end)
echo Python 3 is not installed. Download it from https://www.python.org/downloads/

:end
pause
