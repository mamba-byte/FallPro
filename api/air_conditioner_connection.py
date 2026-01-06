"""
Air Conditioner System Connection API.
FIXED VERSION: Added delays to prevent overwhelming the PIC.
"""

from typing import Optional
from .base_connection import HomeAutomationSystemConnection
import time


class AirConditionerSystemConnection(HomeAutomationSystemConnection):
    
    # UART Command Codes
    CMD_GET_DESIRED_TEMP_LOW = 0x01   # 00000001B
    CMD_GET_DESIRED_TEMP_HIGH = 0x02  # 00000010B
    CMD_GET_AMBIENT_TEMP_LOW = 0x03   # 00000011B
    CMD_GET_AMBIENT_TEMP_HIGH = 0x04  # 00000100B
    CMD_GET_FAN_SPEED = 0x05          # 00000101B
    
    # Set commands: 10xxxxxx (fractional) and 11xxxxxx (integral)
    CMD_SET_DESIRED_TEMP_LOW_MASK = 0x80   # 10xxxxxx
    CMD_SET_DESIRED_TEMP_HIGH_MASK = 0xC0  # 11xxxxxx
    
    def __init__(self, com_port: int = 1, baud_rate: int = 9600):
        """
        Initialize the air conditioner connection.
        
        Args:
            com_port: Communication port number (default: 1)
            baud_rate: Baud rate for communication (default: 9600)
        """
        super().__init__(com_port, baud_rate)
        self._desired_temperature: float = 25.0
        self._ambient_temperature: float = 20.0
        self._fan_speed: int = 0
    
    @property
    def desired_temperature(self) -> float:
        """Get the desired temperature value."""
        return self._desired_temperature
    
    @property
    def ambient_temperature(self) -> float:
        """Get the ambient temperature value."""
        return self._ambient_temperature
    
    @property
    def fan_speed(self) -> int:
        """Get the fan speed in rps."""
        return self._fan_speed
    
    def get_desired_temp(self) -> float:
        """
        Get the desired temperature from board and update internal state.
        
        Returns:
            Desired temperature in Celsius
        """
        if not self.is_connected:
            return self._desired_temperature
        
        # Fetch from board
        desired_high = self._get_desired_temp_high()
        desired_low = self._get_desired_temp_low()
        if desired_high is not None and desired_low is not None:
            self._desired_temperature = float(desired_high) + float(desired_low) / 10.0
        return self._desired_temperature
    
    def get_ambient_temp(self) -> float:
        """
        Get the ambient temperature from board and update internal state.
        
        Returns:
            Ambient temperature in Celsius
        """
        if not self.is_connected:
            return self._ambient_temperature
        
        # Fetch from board
        ambient_high = self._get_ambient_temp_high()
        ambient_low = self._get_ambient_temp_low()
        if ambient_high is not None and ambient_low is not None:
            self._ambient_temperature = float(ambient_high) + float(ambient_low) / 10.0
        return self._ambient_temperature
    
    def get_fan_speed(self) -> int:
        """
        Get the fan speed from board and update internal state.
        
        Returns:
            Fan speed in revolutions per second (rps)
        """
        if not self.is_connected:
            return self._fan_speed
        
        # Fetch from board
        fan_speed_value = self._get_fan_speed()
        if fan_speed_value is not None:
            self._fan_speed = fan_speed_value
        return self._fan_speed
    
    def set_desired_temp(self, temp: float) -> bool:
        if not self.is_connected:
            return False
        
        if temp < 10.0 or temp > 50.0:
            return False
        
        integral_part = int(temp)
        fractional_part = int(round((temp - integral_part) * 10))
        
        integral_part = max(0, min(63, integral_part))
        fractional_part = max(0, min(63, fractional_part))
        
        self._clear_input_buffer()
        time.sleep(0.1)
        
        # Send Fractional
        cmd_low = self.CMD_SET_DESIRED_TEMP_LOW_MASK | (fractional_part & 0x3F)
        if not self._send_byte(cmd_low):
            return False
        
        time.sleep(0.2)  # Wait for PIC write
        
        # Send Integral
        cmd_high = self.CMD_SET_DESIRED_TEMP_HIGH_MASK | (integral_part & 0x3F)
        if not self._send_byte(cmd_high):
            return False
            
        time.sleep(0.2)
        
        self._desired_temperature = temp
        return True
    
    def update(self) -> None:
        """Update all data with delays."""
        if not self.is_connected:
            return
        
        # 1. Get Ambient
        h = self._get_ambient_temp_high()
        time.sleep(0.05)  # Delay
        l = self._get_ambient_temp_low()
        if h is not None and l is not None:
            self._ambient_temperature = float(h) + float(l) / 10.0
        
        time.sleep(0.05)

        # 2. Get Desired
        h = self._get_desired_temp_high()
        time.sleep(0.05)
        l = self._get_desired_temp_low()
        if h is not None and l is not None:
            self._desired_temperature = float(h) + float(l) / 10.0
            
        time.sleep(0.05)

        # 3. Get Fan
        f = self._get_fan_speed()
        if f is not None:
            self._fan_speed = f
    
    # Internal Getters
    def _get_desired_temp_low(self) -> Optional[int]:
        if not self._send_byte(self.CMD_GET_DESIRED_TEMP_LOW):
            return None
        return self._receive_byte_timeout()
    
    def _get_desired_temp_high(self) -> Optional[int]:
        if not self._send_byte(self.CMD_GET_DESIRED_TEMP_HIGH):
            return None
        return self._receive_byte_timeout()
    
    def _get_ambient_temp_low(self) -> Optional[int]:
        if not self._send_byte(self.CMD_GET_AMBIENT_TEMP_LOW):
            return None
        return self._receive_byte_timeout()
    
    def _get_ambient_temp_high(self) -> Optional[int]:
        if not self._send_byte(self.CMD_GET_AMBIENT_TEMP_HIGH):
            return None
        return self._receive_byte_timeout()
    
    def _get_fan_speed(self) -> Optional[int]:
        if not self._send_byte(self.CMD_GET_FAN_SPEED):
            return None
        return self._receive_byte_timeout()

