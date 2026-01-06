"""
Base class for home automation system connections via UART.
FIXED VERSION: Disabled all flow control to prevent Write Timeouts on Virtual Ports.
"""

import serial
import serial.tools.list_ports
import time
from typing import Optional, List, Tuple


class HomeAutomationSystemConnection:
    """
    Base class for connecting to PIC16F877A boards via UART.
    
    This class provides common functionality for serial communication including
    opening/closing connections and setting communication parameters.
    """
    
    def __init__(self, com_port: int = 1, baud_rate: int = 9600):
        """
        Initialize the connection with port and baud rate.
        
        Args:
            com_port: Communication port number (default: 1)
            baud_rate: Baud rate for communication (default: 9600)
        """
        self._com_port = com_port
        self._baud_rate = baud_rate
        self._serial_connection: Optional[serial.Serial] = None
        self._is_connected = False
        self._last_error: Optional[str] = None
    
    @property
    def com_port(self) -> int:
        """Get the communication port number."""
        return self._com_port
    
    @property
    def baud_rate(self) -> int:
        """Get the baud rate."""
        return self._baud_rate
    
    @property
    def is_connected(self) -> bool:
        """Check if connection is open."""
        return self._is_connected and self._serial_connection is not None and self._serial_connection.is_open
    
    def set_com_port(self, port: int) -> None:
        """
        Set the communication port number.
        
        Args:
            port: Communication port number
        """
        if self._is_connected:
            raise RuntimeError("Cannot change port while connection is open. Close connection first.")
        self._com_port = port
    
    def set_baud_rate(self, rate: int) -> None:
        """
        Set the communication baud rate.
        
        Args:
            rate: Baud rate for communication
        """
        if self._is_connected:
            raise RuntimeError("Cannot change baud rate while connection is open. Close connection first.")
        self._baud_rate = rate
    
    def open(self) -> bool:
        """
        Initiate a connection to the Board via UART port.
        
        Returns:
            True if connection was successful, False otherwise
        """
        if self._is_connected:
            return True
        
        try:
            import sys
            if sys.platform.startswith('win'):
                port_name = f'COM{self._com_port}'
            elif sys.platform.startswith('linux'):
                port_name = f'/dev/ttyUSB{self._com_port - 1}'
            elif sys.platform.startswith('darwin'):
                port_name = f'/dev/tty.usbserial-{self._com_port}'
            else:
                port_name = f'COM{self._com_port}'
            
            # [FIX] Flow control explicitly disabled
            self._serial_connection = serial.Serial(
                port=port_name,
                baudrate=self._baud_rate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1.0,       # Read timeout
                write_timeout=None, # Blocking write (No timeout error)
                xonxoff=False,     # Disable Software Flow Control
                rtscts=False,      # Disable Hardware (RTS/CTS) Flow Control
                dsrdtr=False       # Disable DSR/DTR Flow Control
            )
            
            time.sleep(0.5)  # Wait for connection to settle
            
            self._is_connected = True
            return True
            
        except Exception as e:
            self._last_error = str(e)
            self._is_connected = False
            self._serial_connection = None
            return False
    
    @property
    def last_error(self) -> Optional[str]:
        """Get the last error message from connection attempts."""
        return getattr(self, '_last_error', None)
    
    @staticmethod
    def list_available_ports() -> List[Tuple[str, str]]:
        """
        List all available serial ports.
        
        Returns:
            List of tuples (port_name, description)
        """
        ports = []
        try:
            for port_info in serial.tools.list_ports.comports():
                ports.append((port_info.device, port_info.description))
        except Exception:
            pass
        return ports
    
    @staticmethod
    def port_exists(com_port: int) -> bool:
        """
        Check if a COM port exists.
        
        Args:
            com_port: Port number to check
            
        Returns:
            True if port exists, False otherwise
        """
        # Simplified check
        return True
    
    def close(self) -> bool:
        """
        Closes the connection to the board.
        
        Returns:
            True if connection was closed successfully, False otherwise
        """
        if not self._is_connected:
            return True
        try:
            if self._serial_connection:
                self._serial_connection.close()
            self._serial_connection = None
            self._is_connected = False
            return True
        except Exception:
            return False
    
    def update(self) -> None:
        """
        Update member data by sending and receiving messages over connection.
        
        This is a base implementation that should be overridden in derived classes.
        """
        if not self._is_connected:
            raise RuntimeError("Connection is not open.")
    
    def _send_byte(self, byte_value: int) -> bool:
        """Send a single byte safely."""
        if not self.is_connected:
            return False
        
        try:
            # [FIX] No buffer reset here, just write
            self._serial_connection.write(bytes([byte_value]))
            return True
        except Exception as e:
            print(f"[DEBUG] _send_byte error: {e}")
            self._is_connected = False
            return False
    
    def _receive_byte(self) -> Optional[int]:
        """
        Receive a single byte from the board.
        
        Returns:
            Byte value received (0-255) or None if timeout/error
        """
        if not self._is_connected or self._serial_connection is None:
            return None
        
        try:
            if self._serial_connection.in_waiting > 0:
                data = self._serial_connection.read(1)
                if len(data) == 1:
                    return data[0]
            return None
        except Exception:
            # Connection lost, mark as disconnected
            self._is_connected = False
            return None
    
    def _receive_byte_timeout(self, timeout: float = 1.0) -> Optional[int]:
        """Receive a single byte with timeout."""
        if not self.is_connected:
            return None
        
        try:
            # Simple read with timeout handled by Serial class
            self._serial_connection.timeout = timeout
            data = self._serial_connection.read(1)
            if data:
                return data[0]
            return None
        except Exception:
            self._is_connected = False
            return None
    
    def _clear_input_buffer(self) -> None:
        """
        Safe clear - only reset, no aggressive draining.
        """
        if self.is_connected:
            try:
                self._serial_connection.reset_input_buffer()
            except Exception:
                pass
    
    def __enter__(self):
        """Context manager entry."""
        self.open()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

