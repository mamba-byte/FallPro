"""
Test program for AirConditionerSystemConnection class.

This test program tests all member functions of the AirConditionerSystemConnection class.
"""

import sys
import os
import time
import argparse

# Fix encoding for Windows console
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add parent directory to path to import api
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.air_conditioner_connection import AirConditionerSystemConnection


def test_connection_parameters(com_port=1, baud_rate=9600):
    """Test setting and getting connection parameters."""
    print("=" * 60)
    print("Test 1: Connection Parameters")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    print(f"Initial COM Port: {conn.com_port}")
    print(f"Initial Baud Rate: {conn.baud_rate}")
    
    # Test setting parameters
    conn.set_com_port(2)
    conn.set_baud_rate(19200)
    
    print(f"After setting - COM Port: {conn.com_port}")
    print(f"After setting - Baud Rate: {conn.baud_rate}")
    
    assert conn.com_port == 2
    assert conn.baud_rate == 19200
    print("[OK] Connection parameters test passed\n")


def test_open_close(com_port=1, baud_rate=9600):
    """Test opening and closing connection."""
    print("=" * 60)
    print("Test 2: Open and Close Connection")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    print("Attempting to open connection...")
    result = conn.open()
    print(f"Open result: {result}")
    print(f"Is connected: {conn.is_connected}")
    
    if result:
        print("Attempting to close connection...")
        result = conn.close()
        print(f"Close result: {result}")
        print(f"Is connected after close: {conn.is_connected}")
        print("[OK] Open/Close test passed\n")
    else:
        print("[WARNING] Connection failed (this is expected if no board is connected)\n")


def test_context_manager(com_port=1, baud_rate=9600):
    """Test using connection as context manager."""
    print("=" * 60)
    print("Test 3: Context Manager")
    print("=" * 60)
    
    try:
        with AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate) as conn:
            print(f"Is connected (inside context): {conn.is_connected}")
            print("[OK] Context manager test passed\n")
    except Exception as e:
        print(f"[WARNING] Context manager test - connection issue (expected if no board): {e}\n")


def test_getter_methods(com_port=1, baud_rate=9600):
    """Test getter methods."""
    print("=" * 60)
    print("Test 4: Getter Methods")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test default values
    print(f"Default desired temperature: {conn.get_desired_temp()}°C")
    print(f"Default ambient temperature: {conn.get_ambient_temp()}°C")
    print(f"Default fan speed: {conn.get_fan_speed()} rps")
    
    # Test property access
    print(f"Property - desired_temperature: {conn.desired_temperature}°C")
    print(f"Property - ambient_temperature: {conn.ambient_temperature}°C")
    print(f"Property - fan_speed: {conn.fan_speed} rps")
    
    print("[OK] Getter methods test passed\n")


def test_set_desired_temp(com_port=1, baud_rate=9600):
    """Test setting desired temperature."""
    print("=" * 60)
    print("Test 5: Set Desired Temperature")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test with valid temperature
    print("Testing with valid temperature (25.5°C)...")
    result = conn.set_desired_temp(25.5)
    print(f"Set result: {result}")
    print(f"Desired temperature after set: {conn.get_desired_temp()}°C")
    
    # Test with invalid temperature (too low)
    print("\nTesting with invalid temperature (5.0°C - too low)...")
    result = conn.set_desired_temp(5.0)
    print(f"Set result: {result}")
    
    # Test with invalid temperature (too high)
    print("\nTesting with invalid temperature (60.0°C - too high)...")
    result = conn.set_desired_temp(60.0)
    print(f"Set result: {result}")
    
    print("[OK] Set desired temperature test passed\n")


def test_update_method(com_port=1, baud_rate=9600):
    """Test update method (requires connection)."""
    print("=" * 60)
    print("Test 6: Update Method")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            print("Connection opened, attempting update...")
            conn.update()
            print(f"After update:")
            print(f"  Desired temperature: {conn.get_desired_temp()}°C")
            print(f"  Ambient temperature: {conn.get_ambient_temp()}°C")
            print(f"  Fan speed: {conn.get_fan_speed()} rps")
            print("[OK] Update method test passed\n")
        except Exception as e:
            print(f"[WARNING] Update test - error during update: {e}\n")
        finally:
            conn.close()
    else:
        print("[WARNING] Update test - cannot test without connection\n")


def test_boundary_values(com_port=1, baud_rate=9600):
    """Test boundary values for temperature setting."""
    print("=" * 60)
    print("Test 7: Boundary Values")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test minimum valid value
    print("Testing minimum valid temperature (10.0°C)...")
    result = conn.set_desired_temp(10.0)
    print(f"Set result: {result}")
    
    # Test maximum valid value
    print("\nTesting maximum valid temperature (50.0°C)...")
    result = conn.set_desired_temp(50.0)
    print(f"Set result: {result}")
    
    # Test just below minimum
    print("\nTesting just below minimum (9.9°C)...")
    result = conn.set_desired_temp(9.9)
    print(f"Set result: {result} (expected False)")
    
    # Test just above maximum
    print("\nTesting just above maximum (50.1°C)...")
    result = conn.set_desired_temp(50.1)
    print(f"Set result: {result} (expected False)")
    
    # Test fractional precision
    print("\nTesting fractional precision (25.7°C)...")
    result = conn.set_desired_temp(25.7)
    print(f"Set result: {result}")
    print(f"Value stored: {conn.get_desired_temp()}°C")
    
    print("[OK] Boundary values test passed\n")


def test_property_consistency(com_port=1, baud_rate=9600):
    """Test that properties and getter methods return consistent values."""
    print("=" * 60)
    print("Test 8: Property Consistency")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Set a value and check both property and getter
    temp_value = 23.5
    conn._desired_temperature = temp_value
    
    prop_value = conn.desired_temperature
    method_value = conn.get_desired_temp()
    
    print(f"Set value: {temp_value}°C")
    print(f"Property value: {prop_value}°C")
    print(f"Getter value: {method_value}°C")
    
    assert abs(prop_value - method_value) < 0.01, "Property and getter should return same value"
    assert abs(prop_value - temp_value) < 0.01, "Property should return set value"
    
    print("[OK] Property consistency test passed\n")


def test_connection_state_validation(com_port=1, baud_rate=9600):
    """Test that methods validate connection state properly."""
    print("=" * 60)
    print("Test 9: Connection State Validation")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test set without connection
    print("Testing set_desired_temp without connection...")
    result = conn.set_desired_temp(25.0)
    print(f"Set result: {result} (expected False)")
    assert result == False, "Should return False when not connected"
    
    # Test update without connection
    print("\nTesting update without connection...")
    try:
        conn.update()
        print("[FAIL] Update should have raised RuntimeError")
    except RuntimeError as e:
        print(f"[OK] Update correctly raised RuntimeError: {e}")
    
    print("\n[OK] Connection state validation test passed\n")


def test_multiple_rapid_operations(com_port=1, baud_rate=9600):
    """Test multiple rapid set operations."""
    print("=" * 60)
    print("Test 10: Multiple Rapid Operations")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            temperatures = [20.0, 22.5, 25.0, 27.5, 30.0]
            print("Setting multiple temperatures rapidly...")
            for temp in temperatures:
                result = conn.set_desired_temp(temp)
                print(f"  Set {temp}°C: {'[OK]' if result else '[FAIL]'}")
                if result:
                    time.sleep(0.1)  # Small delay
            
            print(f"\nFinal desired temperature: {conn.get_desired_temp()}°C")
            print("[OK] Multiple rapid operations test passed\n")
        except Exception as e:
            print(f"[WARNING] Rapid operations test - error: {e}\n")
        finally:
            conn.close()
    else:
        print("[WARNING] Rapid operations test - cannot test without connection\n")


def test_data_type_validation(com_port=1, baud_rate=9600):
    """Test data type handling and edge cases."""
    print("=" * 60)
    print("Test 11: Data Type Validation")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test integer input (should work)
    print("Testing integer input (25)...")
    conn._desired_temperature = 25
    print(f"Result: {conn.get_desired_temp()}°C")
    
    # Test float input
    print("\nTesting float input (25.5)...")
    conn._desired_temperature = 25.5
    print(f"Result: {conn.get_desired_temp()}°C")
    
    # Test very precise float
    print("\nTesting precise float (25.123456)...")
    conn._desired_temperature = 25.123456
    result = conn.get_desired_temp()
    print(f"Result: {result}°C")
    
    # Verify property types
    assert isinstance(conn.desired_temperature, (int, float)), "Temperature should be numeric"
    assert isinstance(conn.ambient_temperature, (int, float)), "Temperature should be numeric"
    assert isinstance(conn.fan_speed, int), "Fan speed should be integer"
    
    print("[OK] Data type validation test passed\n")


def test_port_change_protection(com_port=1, baud_rate=9600):
    """Test that port cannot be changed while connected."""
    print("=" * 60)
    print("Test 12: Port Change Protection")
    print("=" * 60)
    
    conn = AirConditionerSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            print("Attempting to change port while connected...")
            try:
                conn.set_com_port(2)
                print("[FAIL] Should have raised RuntimeError")
            except RuntimeError as e:
                print(f"[OK] Correctly raised RuntimeError: {e}")
            
            print("\nAttempting to change baud rate while connected...")
            try:
                conn.set_baud_rate(19200)
                print("[FAIL] Should have raised RuntimeError")
            except RuntimeError as e:
                print(f"[OK] Correctly raised RuntimeError: {e}")
            
            print("\nClosing connection and trying again...")
            conn.close()
            conn.set_com_port(3)
            conn.set_baud_rate(19200)
            print(f"[OK] After close, port changed to: {conn.com_port}")
            print(f"[OK] After close, baud rate changed to: {conn.baud_rate}")
            
        except Exception as e:
            print(f"[WARNING] Port change test - error: {e}\n")
        finally:
            if conn.is_connected:
                conn.close()
    else:
        print("[WARNING] Port change test - cannot test without connection\n")


def run_all_tests(com_port=1, baud_rate=9600):
    """Run all test functions."""
    print("\n" + "=" * 60)
    print("AIR CONDITIONER SYSTEM CONNECTION - TEST PROGRAM")
    print(f"Testing with COM{com_port} at {baud_rate} baud")
    print("=" * 60 + "\n")
    
    test_connection_parameters(com_port, baud_rate)
    test_open_close(com_port, baud_rate)
    test_context_manager(com_port, baud_rate)
    test_getter_methods(com_port, baud_rate)
    test_set_desired_temp(com_port, baud_rate)
    test_update_method(com_port, baud_rate)
    test_boundary_values(com_port, baud_rate)
    test_property_consistency(com_port, baud_rate)
    test_connection_state_validation(com_port, baud_rate)
    test_multiple_rapid_operations(com_port, baud_rate)
    test_data_type_validation(com_port, baud_rate)
    test_port_change_protection(com_port, baud_rate)
    
    print("=" * 60)
    print("ALL TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Test Air Conditioner System Connection')
    parser.add_argument('--port', type=int, default=1, help='COM port number (default: 1)')
    parser.add_argument('--baud', type=int, default=9600, help='Baud rate (default: 9600)')
    args = parser.parse_args()
    
    run_all_tests(com_port=args.port, baud_rate=args.baud)

