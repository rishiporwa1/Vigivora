@echo off
cd /d "%~dp0"
set PY=C:\Users\rishi\AppData\Local\Python\bin\python.exe

echo Cleaning up any previous Python processes...
taskkill /F /IM python.exe >nul 2>&1
timeout /t 1 /nobreak >nul

echo Starting Vigivora Flask Server...
start "Vigivora Server" cmd /k ""%PY%" backend\app.py"

timeout /t 3 /nobreak >nul

echo Starting Vigivora GPU Detector...
start "Vigivora Detector" cmd /k ""%PY%" -u backend\detector_web.py"

timeout /t 2 /nobreak >nul
start http://localhost:5000

echo Vigivora launched. Close the two windows or run stop.bat to shut down.
