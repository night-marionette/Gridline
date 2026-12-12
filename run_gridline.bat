@echo off
cd /d "%~dp0"
echo =====================================
echo           GRIDLINE STARTUP
echo =====================================
echo.
where py >nul 2>nul
if %errorlevel%==0 (
  echo Installing required packages...
  py -m pip install -r requirements.txt
  if errorlevel 1 goto failed
  echo.
  echo Starting Gridline...
  py app.py
  goto finished
)
where python >nul 2>nul
if %errorlevel%==0 (
  echo Installing required packages...
  python -m pip install -r requirements.txt
  if errorlevel 1 goto failed
  echo.
  echo Starting Gridline...
  python app.py
  goto finished
)
echo Python was not found. Install Python 3.10 or newer from https://www.python.org/downloads/ and try again.
goto finished
:failed
echo.
echo Setup failed. Check your internet connection and Python installation.
:finished
echo.
echo Press any key to close this window.
pause >nul
