@echo off
REM NetMap Startup Script for Windows

echo ===================================
echo NetMap - Network Topology Visualizer
echo ===================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found. Creating...
    python -m venv venv

    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )

    echo Installing dependencies...
    call venv\Scripts\activate.bat
    pip install --upgrade pip
    pip install -r requirements.txt

    if errorlevel 1 (
        echo Error: Failed to install dependencies
        pause
        exit /b 1
    )
) else (
    call venv\Scripts\activate.bat
)

REM Check if nmap is installed
where nmap >nul 2>&1
if errorlevel 1 (
    echo Error: nmap is not installed
    echo Download and install from: https://nmap.org/download.html
    pause
    exit /b 1
)

REM Create data directory if it doesn't exist
if not exist "data" mkdir data

REM Start the application
echo Starting NetMap server...
echo.
echo Access the web interface at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py
