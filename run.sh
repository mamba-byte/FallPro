#!/bin/bash
# Shell script to run Home Automation System
# This script will request sudo privileges if needed

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1)
echo "Found $PYTHON_VERSION"

# Check if running as root (Linux/Mac)
if [ "$EUID" -eq 0 ]; then
    echo "Running as root..."
else
    echo "Note: Running without root privileges. If you need admin access, run: sudo $0"
fi

# Run the application
echo "Starting Home Automation System..."
python3 application/home_automation_app.py

# Check exit code
if [ $? -ne 0 ]; then
    echo ""
    echo "Application exited with an error."
    read -p "Press Enter to exit..."
fi

