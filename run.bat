@echo off
title K-Tube Downloader Launcher
echo ====================================================
echo   K-Tube Downloader (YouTube Downloader) Launcher
echo ====================================================
echo.
echo [1/2] Checking and installing required packages...
pip install -r requirements.txt
echo.
echo [2/2] Launching K-Tube Downloader...
python app.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to run the application. Please make sure Python is installed and added to PATH.
    pause
)
