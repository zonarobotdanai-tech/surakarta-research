@echo off
rem Open the Research Tracker server control panel (Start/Stop buttons, phone access).
cd /d "%~dp0tracker"
where pythonw >nul 2>nul && (start "" pythonw control.py & exit /b)
where pyw >nul 2>nul && (start "" pyw -3 control.py & exit /b)
where python >nul 2>nul && (start "" python control.py & exit /b)
where py >nul 2>nul && (start "" py -3 control.py & exit /b)
echo Python 3 is not installed. Download it from https://www.python.org/downloads/
pause
