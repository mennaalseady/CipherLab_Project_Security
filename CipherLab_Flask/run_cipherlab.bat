@echo off
REM Starts CipherLab on Windows (double-click this file)
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 ( py -3 main.py ) else ( python main.py )
if errorlevel 1 (
  echo.
  echo Could not start CipherLab. Did you run:  pip install -r requirements.txt ?
  pause
)
