# Home Automation System - PIC16F877A Project

This project implements a distributed embedded system for home automation using two PIC16F877A microcontrollers connected to a PC via UART communication.

## Project Structure

```
FallPro/
├── api/                    # API source code
│   ├── __init__.py
│   ├── base_connection.py
│   ├── air_conditioner_connection.py
│   └── curtain_control_connection.py
├── tests/                  # Test programs for API
│   ├── test_air_conditioner.py
│   └── test_curtain_control.py
├── application/            # PC application
│   └── home_automation_app.py
├── assembly/               # PIC16F877A assembly code
│   ├── board1.asm         # Board #1 - Air Conditioner System
│   └── board2.asm         # Board #2 - Curtain Control System
├── docs/                   # Documentation
│   └── pin_connections.md
└── requirements.txt
```

## Requirements

- Python 3.7+
- pyserial library
- tkinter (included with Python, but see macOS note below)

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

**Note for macOS users:** If you're using Homebrew Python and encounter tkinter errors (`ModuleNotFoundError: No module named '_tkinter'`), install tkinter support:

```bash
brew install python-tk@3.14
```

Or use the system Python (which includes tkinter):
```bash
/usr/bin/python3 application/home_automation_app.py
```

## Usage

### Running the Application

**Windows Users (Recommended):**

Double-click `run_as_admin.bat` to run the application with Administrator privileges. This is required for COM port access.

Alternatively, you can run it from command prompt:
```bash
python application/home_automation_app.py
```

**Linux/Mac Users:**

Make the script executable and run it:
```bash
chmod +x run.sh
./run.sh
```

Or run directly with Python:
```bash
python3 application/home_automation_app.py
```

**Application Features:**
- Connect to Board #1 (Air Conditioner System) via UART
- Connect to Board #2 (Curtain Control System) via UART
- View real-time system parameters
- Set desired temperature (10.0-50.0°C)
- Set desired curtain status (0-100%)
- Modern, user-friendly GUI interface

**Connection Setup:**

For detailed port configuration instructions, see: [VSPE Port Setup Guide](docs/VSPE_PORT_SETUP.md)

Quick setup:
1. Install VSPE (Virtual Serial Port Emulator) - see guide above
2. Create virtual port pairs: COM3↔COM4 for Board #1, COM5↔COM6 for Board #2
3. Configure PICSimLab UART modules to use COM4 and COM6
4. In Python app: Set COM Port to 3 for AC, 5 for CC
5. Set baud rate to 9600 for both boards
6. Click "Connect" buttons

### Running API Tests

Test the API classes individually:

```bash
# Test Air Conditioner API
python tests/test_air_conditioner.py

# Test Curtain Control API
python tests/test_curtain_control.py
```

**Note:** Test programs will attempt to connect to the boards. If no board is connected, the connection tests will show warnings (expected behavior).

## System Overview

### Architecture
The system uses a **Star Topology** where both boards communicate with the PC application, not with each other. Each board operates independently and communicates via separate UART ports.

For detailed architecture information, see: [System Architecture Documentation](docs/SYSTEM_ARCHITECTURE.md)

### Board #1: Air Conditioner System
- Temperature control (LM35 sensor, heater, fan)
- Keypad input for desired temperature
- 7-segment display
- UART communication (COM3/4 via VSPE)
- **Input:** Keypad
- **Output:** Heater, Fan, Display

### Board #2: Curtain Control System
- Step motor for curtain control
- LDR light sensor
- BMP180 pressure/temperature sensor
- Rotary potentiometer
- LCD display
- UART communication (COM5/6 via VSPE)
- **Input:** Sensors (LDR, BMP180, Potentiometer)
- **Output:** Motor, LCD

### Communication Model
- **Board #1 ↔ PC:** UART on COM3 (Python) ↔ COM4 (PICSimLab)
- **Board #2 ↔ PC:** UART on COM5 (Python) ↔ COM6 (PICSimLab)
- **Board #1 ↔ Board #2:** ❌ **No direct communication** - Coordinated via PC

## API Documentation

The API provides high-level classes for communicating with both boards:
- `HomeAutomationSystemConnection`: Base class for UART communication
- `AirConditionerSystemConnection`: Derived class for air conditioner control
- `CurtainControlSystemConnection`: Derived class for curtain control

