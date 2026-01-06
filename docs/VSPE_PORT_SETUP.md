# VSPE Port Setup Guide

This guide explains how to set up Virtual Serial Ports (VSPE) for communication between the Python application and PICSimLab.

## Why Virtual Serial Ports?

PICSimLab needs exclusive access to COM ports. When both PICSimLab and the Python application try to use the same physical COM port, you'll get an "Access denied" error. Virtual Serial Port software creates a pair of connected virtual ports - one for PICSimLab and one for the Python application - allowing them to communicate seamlessly.

## Required Software

**VSPE (Virtual Serial Port Emulator)**
- Download from: https://www.eterlogic.com/Products.VSPE.html
- Free version available (VSPE Community)
- Alternative: com0com (https://sourceforge.net/projects/com0com/)

## Step-by-Step Setup Guide

### Step 1: Install VSPE

1. Download VSPE from the official website
2. Run the installer
3. Follow the installation wizard
4. Launch VSPE after installation

### Step 2: Create Virtual Port Pair for Board #1 (Air Conditioner)

1. **Open VSPE Application**
   - Launch VSPE from Start Menu or Desktop shortcut

2. **Create New Connection**
   - Click the **"+"** (Add) button or press `Ctrl+N`
   - Select **"Virtual Port Pair"** from the device types
   - Click **"OK"**

3. **Configure Port Pair**
   - **Port 1:** COM3 (or any available COM port)
   - **Port 2:** COM4 (or any available COM port)
   - **Name:** (Optional) "Board1_AC" or leave default
   - Click **"OK"**

4. **Activate the Connection**
   - Find your newly created port pair in the list
   - Click the **green "ON" button** (or right-click → "Start")
   - The status should change to **"Active"** (green)

### Step 3: Create Virtual Port Pair for Board #2 (Curtain Control)

1. **Create Another Connection**
   - Click **"+"** button again
   - Select **"Virtual Port Pair"**
   - Click **"OK"**

2. **Configure Second Port Pair**
   - **Port 1:** COM5 (use different ports from Board #1)
   - **Port 2:** COM6 (use different ports from Board #1)
   - Click **"OK"**

3. **Activate the Connection**
   - Click the **green "ON" button** for the second pair
   - Both pairs should now be **Active**

### Step 4: Configure PICSimLab

#### For Board #1 (Air Conditioner):

1. Open PICSimLab
2. Load Board #1 file (`board1.pzw`)
3. Find the **UART module** in the simulation
4. **Double-click** the UART module to open properties
5. Set the following:
   - **Port:** COM4 (the second port from your VSPE pair)
   - **Speed:** 9600
   - **Enable:** Check the "CONN" checkbox
   - Click **"OK"**

#### For Board #2 (Curtain Control):

1. Open PICSimLab (or second instance)
2. Load Board #2 file (`board2.pzw`)
3. Find the **UART module** in the simulation
4. **Double-click** the UART module to open properties
5. Set the following:
   - **Port:** COM6 (the second port from your VSPE pair)
   - **Speed:** 9600
   - **Enable:** Check the "CONN" checkbox
   - Click **"OK"**

### Step 5: Configure Python Application

1. **Start the Python Application**
   - Run `run_as_admin.bat` (or launch normally)
   - Click "Connect" for Air Conditioner (Board #1)

2. **Air Conditioner Connection Settings:**
   - **COM Port:** Enter `3` (the first port from your VSPE pair)
   - **Baud Rate:** Select `9600`
   - Click **"Connect"** button

3. **Curtain Control Connection Settings:**
   - **COM Port:** Enter `5` (the first port from your VSPE pair)
   - **Baud Rate:** Select `9600`
   - Click **"Connect"** button

## Port Configuration Summary

| Component | Port Number | Notes |
|-----------|------------|-------|
| **Board #1 VSPE Pair** | COM3 ↔ COM4 | Virtual connection |
| **Python App (Board #1)** | COM3 | First port of pair |
| **PICSimLab (Board #1)** | COM4 | Second port of pair |
| **Board #2 VSPE Pair** | COM5 ↔ COM6 | Virtual connection |
| **Python App (Board #2)** | COM5 | First port of pair |
| **PICSimLab (Board #2)** | COM6 | Second port of pair |

## VSPE Settings (Advanced)

### Port Pair Properties

Right-click on a port pair → **"Properties"** to access:

1. **General Tab:**
   - **Enable bitrate emulation:** ✓ Checked (recommended)
   - **Handshake:** Full (default)

2. **Pinout Tab:**
   - RxD and TxD should be **crossed** (automatically configured)
   - Other pins can use default settings

### Recommended Settings

- **Enable bitrate emulation:** Enabled
- **Handshake:** Full
- **DTR to RI:** Enabled
- **DTR to DCD:** Enabled

## Verification Steps

1. **Check VSPE Status:**
   - Port pairs should show **"Active"** (green)
   - No error messages in VSPE window

2. **Check PICSimLab:**
   - UART module shows correct COM port
   - CONN checkbox is checked
   - Board simulation is running (Run button active)

3. **Check Python Application:**
   - Connection status shows **"● Connected"** (green)
   - No error messages when connecting
   - Can read/write values successfully

## Troubleshooting

### Problem: "Access Denied" Error

**Solution:**
- Make sure VSPE port pair is **Active** (green ON button)
- Check that port numbers match in VSPE, PICSimLab, and Python app
- Try closing and reopening PICSimLab
- Restart VSPE application

### Problem: No Communication

**Solution:**
- Verify port numbers are correct (see configuration summary above)
- Check that PICSimLab board is **running** (Run button active)
- Ensure baud rates match (9600 in both PICSimLab and Python app)
- Check UART module is connected to board's TX/RX pins in PICSimLab

### Problem: Port Already in Use

**Solution:**
- Close any other applications using the same COM port
- Stop and restart the VSPE port pair
- Restart the Python application

### Problem: Port Numbers Not Available

**Solution:**
- Use different COM port numbers (COM7-COM8, COM9-COM10, etc.)
- Check Windows Device Manager to see which COM ports are in use
- Avoid ports COM1 and COM2 (often reserved by Windows)

## Starting Order

For best results, start components in this order:

1. **Start VSPE** and activate port pairs
2. **Start PICSimLab** and load board files
3. **Configure UART modules** in PICSimLab (COM ports, baud rate)
4. **Start PICSimLab simulation** (Run button)
5. **Start Python application** and connect to boards

## Notes

- **Keep VSPE running** while using the application
- Port pairs must remain **Active** during use
- You can **minimize VSPE** but don't close it
- Port configurations are saved in VSPE for next session
- If you restart your computer, you'll need to reactivate port pairs in VSPE

## Alternative: com0com

If you prefer com0com instead of VSPE:

1. Install com0com from SourceForge
2. Use `setupc.exe` to create port pairs
3. Follow similar configuration steps
4. Note: com0com uses different terminology but works similarly

## Quick Reference Card

```
┌─────────────────────────────────────────────┐
│ VSPE PORT SETUP - QUICK REFERENCE          │
├─────────────────────────────────────────────┤
│ Board #1 (Air Conditioner):                │
│   VSPE: COM3 ↔ COM4                        │
│   Python: COM3                             │
│   PICSimLab: COM4                          │
├─────────────────────────────────────────────┤
│ Board #2 (Curtain Control):                │
│   VSPE: COM5 ↔ COM6                        │
│   Python: COM5                             │
│   PICSimLab: COM6                          │
├─────────────────────────────────────────────┤
│ Baud Rate: 9600 (all)                      │
│ VSPE: Must be Active (green)               │
│ PICSimLab: Board must be Running           │
└─────────────────────────────────────────────┘
```

