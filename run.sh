#!/bin/bash
# NetMap Startup Script

echo "==================================="
echo "NetMap - Network Topology Visualizer"
echo "==================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Warning: Running without root privileges."
    echo "Some network scanning features may be limited."
    echo "For full functionality, run with: sudo ./run.sh"
    echo ""
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv venv

    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi

    echo "Installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt

    if [ $? -ne 0 ]; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
else
    source venv/bin/activate
fi

# Check if nmap is installed
if ! command -v nmap &> /dev/null; then
    echo "Error: nmap is not installed"
    echo "Install it with: sudo apt-get install nmap"
    exit 1
fi

# Create data directory if it doesn't exist
mkdir -p data

# Start the application
echo "Starting NetMap server..."
echo ""
echo "Access the web interface at: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
