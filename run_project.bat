@echo off
title Smart Attendance Predictor - B.Tech CSE Project
echo Starting Smart Attendance Predictor...

py --version >nul 2>nul
if %errorlevel%==0 (
    py "%~dp0app.py"
    goto :end
)

python --version >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0app.py"
    goto :end
)

for %%P in ("%LOCALAPPDATA%\Programs\Python\Python314\python.exe" "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" "%LOCALAPPDATA%\Programs\Python\Python315\python.exe") do (
    if exist %%P (
        %%P "%~dp0app.py"
        goto :end
    )
)

echo Python was not found. Please install Python 3.8+ from python.org.
pause
:end
