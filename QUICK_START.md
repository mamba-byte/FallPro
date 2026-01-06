# Quick Start Guide

## Windows Users

### Option 1: Double-click Script (Easiest)
1. **Double-click `run_as_admin.bat`** in the FallPro folder
2. Click "Yes" when Windows asks for Administrator privileges
3. The application will start automatically

### Option 2: PowerShell Script
1. Right-click on `run_as_admin.ps1`
2. Select "Run with PowerShell"
3. Click "Yes" when Windows asks for Administrator privileges

### Option 3: Command Prompt (Manual)
1. Open Command Prompt as Administrator
2. Navigate to the FallPro folder:
   ```cmd
   cd path\to\FallPro
   ```
3. Run the application:
   ```cmd
   python application\home_automation_app.py
   ```

## Linux/Mac Users

1. Make the script executable:
   ```bash
   chmod +x run.sh
   ```

2. Run the script:
   ```bash
   ./run.sh
   ```

   Or if you need admin privileges:
   ```bash
   sudo ./run.sh
   ```

## Notes

- **Windows**: Administrator privileges are required to access COM ports. The `.bat` and `.ps1` scripts will automatically request admin rights.

- **Linux/Mac**: You may need to run with `sudo` if you need to access serial ports without permission issues.

- Make sure Python 3.7+ is installed and added to your PATH.

- For virtual serial ports (VSPE/com0com), you may not need admin privileges, but it's recommended for compatibility.

