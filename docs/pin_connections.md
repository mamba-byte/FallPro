# Pin Connection Documentation

## Board #1 - Air Conditioner System (PIC16F877A)

### Temperature Control Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| LM35 Temperature Sensor | AN0 (RA0) | Analog Input | Ambient temperature sensor |
| Heater | RB0 | Digital Output | Heating element control |
| Fan | RB1 | Digital Output | Fan control |
| Infrared Tachometer | RB2 | Digital Input | Fan speed measurement |

### 7-Segment Display Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Segments a-g | RD0-RD6 | Digital Output | Segment control |
| Point (dp) | RD7 | Digital Output | Decimal point |
| D1-D4 | RE0-RE3 | Digital Output | Display selection |

### Keypad Module (4x4)
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Row 1-4 | RB4-RB7 | Digital Output | Row selection |
| Column 1-4 | RC0-RC3 | Digital Input | Column reading |

### UART Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| TX | RC6 | Digital Output | UART transmit |
| RX | RC7 | Digital Input | UART receive |

## Board #2 - Curtain Control System (PIC16F877A)

### Step Motor Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Coil 1 | RB0 | Digital Output | Motor coil 1 |
| Coil 2 | RB1 | Digital Output | Motor coil 2 |
| Coil 3 | RB2 | Digital Output | Motor coil 3 |
| Coil 4 | RB3 | Digital Output | Motor coil 4 |

### LDR Light Sensor Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Analog Output | AN0 (RA0) | Analog Input | Light intensity reading |
| Digital Output | RD0 | Digital Input | Threshold comparison |

### BMP180 Module (I2C)
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| SDA | RC4 | I2C Data | I2C data line |
| SCL | RC3 | I2C Clock | I2C clock line |

### Rotary Potentiometer Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Analog Output | AN1 (RA1) | Analog Input | Potentiometer position (0-5V) |

### LCD Module (HD44780)
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| Data 0-7 | RD0-RD7 | Digital I/O | LCD data bus |
| RS | RE0 | Digital Output | Register select |
| E | RE1 | Digital Output | Enable |
| RW | RE2 | Digital Output | Read/Write |

### UART Module
| Component | PIC Pin | Type | Description |
|-----------|---------|------|-------------|
| TX | RC6 | Digital Output | UART transmit |
| RX | RC7 | Digital Input | UART receive |

## Communication Parameters

- Baud Rate: 9600 (default, configurable)
- Data Format: 8N1 (8 data bits, no parity, 1 stop bit)
- Virtual Serial Ports: Use COM1/COM2 or similar via virtual port software

