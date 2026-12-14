@echo off
rem Start the Research Tracker on Windows.
rem   Desktop window if pywebview is installed, otherwise the default browser.
cd /d "%~dp0tracker"

where pythonw >nul 2>nul && (start "" pythonw app.py %* & exit /b)
where pyw >nul 2>nul && (start "" pyw -3 app.py %* & exit /b)
where python >nul 2>nul && (python app.py %* & exit /b)
where py >nul 2>nul && (py -3 app.py %* & exit /b)

echo Python 3 is not installed. Download it from https://www.python.org/downloads/
pause
