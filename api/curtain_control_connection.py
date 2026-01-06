"""
Curtain Control System Connection API.

This module implements the CurtainControlSystemConnection class for
communicating with Board #2 (Curtain Control System) via UART.
"""

from typing import Optional
from .base_connection import HomeAutomationSystemConnection
import time


class CurtainControlSystemConnection(HomeAutomationSystemConnection):
    """
    Connection class for Curtain Control System (Board #2).
    
    This class handles communication with the curtain control board,
    allowing reading and setting of curtain status, outdoor temperature,
    outdoor pressure, and light intensity.
    """
    
    # UART Command Codes
    CMD_GET_DESIRED_CURTAIN_LOW = 0x01     # 00000001B
    CMD_GET_DESIRED_CURTAIN_HIGH = 0x02    # 00000010B
    CMD_GET_OUTDOOR_TEMP_LOW = 0x03        # 00000011B
    CMD_GET_OUTDOOR_TEMP_HIGH = 0x04       # 00000100B
    CMD_GET_OUTDOOR_PRESS_LOW = 0x05       # 00000101B
    CMD_GET_OUTDOOR_PRESS_HIGH = 0x06      # 00000110B
    CMD_GET_LIGHT_INTENSITY_LOW = 0x07     # 00000111B
    CMD_GET_LIGHT_INTENSITY_HIGH = 0x08    # 00001000B
    
    # Set commands: 10xxxxxx (fractional) and 11xxxxxx (integral)
    CMD_SET_DESIRED_CURTAIN_LOW_MASK = 0x80   # 10xxxxxx
    CMD_SET_DESIRED_CURTAIN_HIGH_MASK = 0xC0  # 11xxxxxx
    
    def __init__(self, com_port: int = 2, baud_rate: int = 9600):
        """
        Initialize the curtain control connection.
        
        Args:
            com_port: Communication port number (default: 2)
            baud_rate: Baud rate for communication (default: 9600)
        """
        super().__init__(com_port, baud_rate)
        self._curtain_status: float = 0.0  # 0-100%
        self._outdoor_temperature: float = 20.0
        self._outdoor_pressure: float = 1013.25  # hPa
        self._light_intensity: float = 0.0  # Lux
    
    @property
    def curtain_status(self) -> float:
        """Get the current curtain status."""
        return self._curtain_status
    
    @property
    def outdoor_temperature(self) -> float:
        """Get the outdoor temperature value."""
        return self._outdoor_temperature
    
    @property
    def outdoor_pressure(self) -> float:
        """Get the outdoor pressure value."""
        return self._outdoor_pressure
    
    @property
    def light_intensity(self) -> float:
        """Get the light intensity value."""
        return self._light_intensity
    
    def get_outdoor_temp(self) -> float:
        """
        Get the outdoor temperature from board and update internal state.
        
        Returns:
            Outdoor temperature in Celsius
        """
        if not self.is_connected:
            return self._outdoor_temperature
        
        # Fetch from board (single byte, no fractional)
        temp_byte = self._get_outdoor_temp_high()
        if temp_byte is not None:
            self._outdoor_temperature = float(temp_byte)
        return self._outdoor_temperature
    
    def get_outdoor_press(self) -> float:
        """
        Get the outdoor pressure from board and update internal state.
        
        Returns:
            Outdoor pressure in hectopascals (hPa)
        """
        if not self.is_connected:
            return self._outdoor_pressure
        
        # Fetch from board (single byte low)
        press_low = self._get_outdoor_press_low()
        if press_low is not None:
            self._outdoor_pressure = float(press_low)
        return self._outdoor_pressure
    
    def get_light_intensity(self) -> float:
        """
        Get the light intensity from board and update internal state.
        
        Returns:
            Light intensity in Lux
        """
        if not self.is_connected:
            return self._light_intensity
        
        # Fetch from board (single byte, no fractional)
        light_byte = self._get_light_intensity_high()
        if light_byte is not None:
            self._light_intensity = float(light_byte)
        return self._light_intensity
    
    def get_curtain_status(self) -> float:
        """
        Get the curtain status from board and update internal state.
        
        Returns:
            Curtain status in percent (0.0-100.0)
        """
        if not self.is_connected:
            return self._curtain_status
        
        # Fetch from board (two bytes: high and fractional)
        curtain_high = self._get_desired_curtain_high()
        curtain_low = self._get_desired_curtain_low()
        if curtain_high is not None and curtain_low is not None:
            # Reference uses /100.0 for fractional part
            self._curtain_status = float(curtain_high) + float(curtain_low) / 100.0
        return self._curtain_status
    
    def set_curtain_status(self, status: float) -> bool:
        """
        Set the desired curtain status by sending message to the board.
        
        Args:
            status: Desired curtain status in percent (0.0-100.0)
            
        Returns:
            True if command was sent successfully, False otherwise
        """
        if not self.is_connected:
            return False
        
        # Validate curtain status range
        if status < 0.0 or status > 100.0:
            print(f"Curtain status {status} is out of valid range (0.0-100.0)")
            return False
        
        # Split status into integral and fractional parts (match reference implementation)
        integral_part = int(status)
        
        # Reference uses round() to handle floating point errors, then multiply by 100
        fractional_part = int(round((status - integral_part) * 100))
        
        # Handle rounding edge case: if fractional becomes 100, adjust
        if fractional_part >= 100:
            fractional_part = 0
            integral_part += 1
            if integral_part > 100:
                integral_part = 100
        
        # Ensure parts are within 6-bit range (0-63)
        integral_part = max(0, min(63, integral_part))
        fractional_part = max(0, min(63, fractional_part))
        
        # Send fractional part: 10xxxxxx (0x80 | fractional)
        cmd_low = self.CMD_SET_DESIRED_CURTAIN_LOW_MASK | (fractional_part & 0x3F)
        if not self._send_byte(cmd_low):
            return False
        
        # Small delay between commands
        import time
        time.sleep(0.05)
        
        # Send integral part: 11xxxxxx (0xC0 | integral)
        cmd_high = self.CMD_SET_DESIRED_CURTAIN_HIGH_MASK | (integral_part & 0x3F)
        if not self._send_byte(cmd_high):
            return False
        
        # Update local value if successful
        self._curtain_status = status
        return True
    
    def update(self) -> None:
        """
        Update member data by sending and receiving messages over connection.
        Gets all data (curtain status, outdoor temperature, outdoor pressure, light intensity).
        
        Note: Based on actual assembly implementation:
        - Outdoor temperature: Single byte (0x04), fractional always 0
        - Outdoor pressure: Single byte low (0x06), represents 2-digit value (tens/ones)
        - Light intensity: Single byte (0x08), fractional always 0
        - Curtain status: Two bytes (high 0x02, low/fractional 0x01)
        """
        if not self.is_connected:
            raise RuntimeError("Connection is not open. Call open() first.")
        
        # CRITICAL: Complete buffer cleanup before starting any communication
        # Clear both input and output buffers to ensure clean state
        if self._serial_connection:
            try:
                self._serial_connection.reset_input_buffer()
                self._serial_connection.reset_output_buffer()
            except Exception:
                pass
        time.sleep(0.1)  # Allow time for buffer clearing to complete
        
        # CRITICAL: Sequential request-response pattern - ONE command at a time
        # Each command must complete before starting the next one
        
        # 1. Update outdoor temperature (single byte, no fractional part)
        temp_byte = self._get_outdoor_temp_high()
        if temp_byte is not None:
            self._outdoor_temperature = float(temp_byte)
        time.sleep(0.1)  # Delay between commands for polling-based board
        
        # 2. Update outdoor pressure (single byte low, represents 2-digit value 00-99)
        # Assembly sends DISP_PRESS_L which is the low 2 digits of pressure
        # Pressure format in LCD: DISP_PRESS_H (2 digits) + DISP_PRESS_L (2 digits) = 4 digits total
        # Example: DISP_PRESS_H=10, DISP_PRESS_L=13 → 1013 hPa
        # UART limitation: Only DISP_PRESS_L is available via command 0x06
        # DISP_PRESS_H is not accessible via UART, so we can only get the last 2 digits
        press_low = self._get_outdoor_press_low()
        if press_low is not None:
            # DISP_PRESS_L is a 2-digit value (0-99) representing the last 2 digits
            # Since we don't have DISP_PRESS_H, we store just the low part
            # The actual pressure would be: (DISP_PRESS_H * 100) + DISP_PRESS_L
            # For API purposes, store the low 2 digits
            # Note: Full pressure cannot be determined without DISP_PRESS_H
            self._outdoor_pressure = float(press_low)
        time.sleep(0.1)  # Delay between commands
        
        # 3. Update light intensity (single byte, no fractional part)
        light_byte = self._get_light_intensity_high()
        if light_byte is not None:
            self._light_intensity = float(light_byte)
        time.sleep(0.1)  # Delay between commands
        
        # 4. Update desired curtain status (two bytes: high and fractional)
        # CRITICAL: Read high first, then low (as per protocol)
        curtain_high = self._get_desired_curtain_high()
        time.sleep(0.1)  # Delay between curtain bytes
        curtain_low = self._get_desired_curtain_low()
        if curtain_high is not None and curtain_low is not None:
            # Match reference: fractional part divided by 100
            self._curtain_status = float(curtain_high) + float(curtain_low) / 100.0
    
    def _get_desired_curtain_low(self) -> Optional[int]:
        """Get desired curtain status fractional part from board."""
        if not self._is_connected or self._serial_connection is None:
            return None
        
        # CRITICAL STEP 1: Clear input buffer completely before sending
        try:
            self._serial_connection.reset_input_buffer()
            # Wait a bit and check again to ensure buffer is really empty
            time.sleep(0.02)
            # Drain any remaining data
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)  # Small delay after clearing
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_DESIRED_CURTAIN_LOW):
            return None
        
        # CRITICAL STEP 3: Board2 uses polling - wait for main loop to process command
        time.sleep(0.15)  # Increased delay for polling-based board
        
        # CRITICAL STEP 4: Read response with timeout (blocking read)
        response = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean after reading response
        if response is not None:
            time.sleep(0.02)
            try:
                # If there's extra data, it means sync is lost - clear it
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        return response
    
    def _get_desired_curtain_high(self) -> Optional[int]:
        """Get desired curtain status integral part from board."""
        if not self._is_connected or self._serial_connection is None:
            return None
        
        # CRITICAL STEP 1: Clear input buffer completely before sending
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            # Drain any remaining data
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_DESIRED_CURTAIN_HIGH):
            return None
        
        # CRITICAL STEP 3: Wait for polling-based board to process
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        response = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if response is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        return response
    
    def _get_outdoor_temp_low(self) -> Optional[int]:
        """
        Get outdoor temperature fractional part from board.
        
        Note: Assembly implementation always returns 0 for this command (0x03).
        This method is kept for API compatibility but will always return 0.
        """
        if not self._is_connected or self._serial_connection is None:
            return 0
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_OUTDOOR_TEMP_LOW):
            return 0
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        result = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if result is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        # Assembly always sends 0, but return it anyway
        return result if result is not None else 0
    
    def _get_outdoor_temp_high(self) -> Optional[int]:
        """
        Get outdoor temperature integral part from board.
        
        Note: Assembly returns DISP_TEMP (single byte, 0-255) for command 0x04.
        This is the actual temperature value, not a high/low split.
        """
        if not self._is_connected or self._serial_connection is None:
            return None
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_OUTDOOR_TEMP_HIGH):
            return None
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        response = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if response is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        return response
    
    def _get_outdoor_press_low(self) -> Optional[int]:
        """
        Get outdoor pressure low byte from board.
        
        Note: Assembly returns DISP_PRESS_L (single byte, 0-99) for command 0x06.
        This represents the 2-digit low part of pressure.
        The high byte (DISP_PRESS_H) is not available via UART.
        """
        if not self._is_connected or self._serial_connection is None:
            return None
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_OUTDOOR_PRESS_LOW):
            return None
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        response = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if response is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        return response
    
    def _get_outdoor_press_high(self) -> Optional[int]:
        """
        Get outdoor pressure high byte from board.
        
        Note: Assembly implementation always returns 0 for this command (0x05).
        The actual pressure high byte (DISP_PRESS_H) is not available via UART.
        """
        if not self._is_connected or self._serial_connection is None:
            return 0
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_OUTDOOR_PRESS_HIGH):
            return 0
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        result = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if result is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        # Assembly always sends 0, but return it anyway
        return result if result is not None else 0
    
    def _get_light_intensity_low(self) -> Optional[int]:
        """
        Get light intensity fractional part from board.
        
        Note: Assembly implementation always returns 0 for this command (0x07).
        This method is kept for API compatibility but will always return 0.
        """
        if not self._is_connected or self._serial_connection is None:
            return 0
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_LIGHT_INTENSITY_LOW):
            return 0
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        result = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if result is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        # Assembly always sends 0, but return it anyway
        return result if result is not None else 0
    
    def _get_light_intensity_high(self) -> Optional[int]:
        """
        Get light intensity integral part from board.
        
        Note: Assembly returns LDR_VALUE (single byte, 0-255) for command 0x08.
        This is the actual light intensity value, not a high/low split.
        """
        if not self._is_connected or self._serial_connection is None:
            return None
        
        # CRITICAL STEP 1: Clear input buffer completely
        try:
            self._serial_connection.reset_input_buffer()
            time.sleep(0.02)
            while self._serial_connection.in_waiting > 0:
                self._serial_connection.read(self._serial_connection.in_waiting)
        except Exception:
            pass
        
        time.sleep(0.03)
        
        # CRITICAL STEP 2: Send command
        if not self._send_byte(self.CMD_GET_LIGHT_INTENSITY_HIGH):
            return None
        
        # CRITICAL STEP 3: Wait for polling-based processing
        time.sleep(0.15)
        
        # CRITICAL STEP 4: Read response
        response = self._receive_byte_timeout(timeout=0.8)
        
        # CRITICAL STEP 5: Verify buffer is clean
        if response is not None:
            time.sleep(0.02)
            try:
                if self._serial_connection.in_waiting > 0:
                    self._serial_connection.reset_input_buffer()
            except Exception:
                pass
        
        return response

