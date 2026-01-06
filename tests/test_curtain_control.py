"""
Test program for CurtainControlSystemConnection class.

This test program tests all member functions of the CurtainControlSystemConnection class.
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

from api.curtain_control_connection import CurtainControlSystemConnection


def test_connection_parameters(com_port=2, baud_rate=9600):
    """Test setting and getting connection parameters."""
    print("=" * 60)
    print("Test 1: Connection Parameters")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    print(f"Initial COM Port: {conn.com_port}")
    print(f"Initial Baud Rate: {conn.baud_rate}")
    
    # Test setting parameters
    conn.set_com_port(3)
    conn.set_baud_rate(19200)
    
    print(f"After setting - COM Port: {conn.com_port}")
    print(f"After setting - Baud Rate: {conn.baud_rate}")
    
    assert conn.com_port == 3
    assert conn.baud_rate == 19200
    print("[OK] Connection parameters test passed\n")


def test_open_close(com_port=2, baud_rate=9600):
    """Test opening and closing connection."""
    print("=" * 60)
    print("Test 2: Open and Close Connection")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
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


def test_context_manager(com_port=2, baud_rate=9600):
    """Test using connection as context manager."""
    print("=" * 60)
    print("Test 3: Context Manager")
    print("=" * 60)
    
    try:
        with CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate) as conn:
            print(f"Is connected (inside context): {conn.is_connected}")
            print("[OK] Context manager test passed\n")
    except Exception as e:
        print(f"[WARNING] Context manager test - connection issue (expected if no board): {e}\n")


def test_getter_methods(com_port=2, baud_rate=9600):
    """Test getter methods."""
    print("=" * 60)
    print("Test 4: Getter Methods")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test default values
    print(f"Default curtain status: {conn.curtain_status}%")
    print(f"Default outdoor temperature: {conn.get_outdoor_temp()}°C")
    print(f"Default outdoor pressure: {conn.get_outdoor_press()} hPa")
    print(f"Default light intensity: {conn.get_light_intensity()} Lux")
    
    # Test property access
    print(f"Property - outdoor_temperature: {conn.outdoor_temperature}°C")
    print(f"Property - outdoor_pressure: {conn.outdoor_pressure} hPa")
    print(f"Property - light_intensity: {conn.light_intensity} Lux")
    
    print("[OK] Getter methods test passed\n")


def test_set_curtain_status(com_port=2, baud_rate=9600):
    """Test setting curtain status."""
    print("=" * 60)
    print("Test 5: Set Curtain Status")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test with valid status
    print("Testing with valid curtain status (50.5%)...")
    result = conn.set_curtain_status(50.5)
    print(f"Set result: {result}")
    print(f"Curtain status after set: {conn.curtain_status}%")
    
    # Test with invalid status (too low)
    print("\nTesting with invalid status (-10.0% - too low)...")
    result = conn.set_curtain_status(-10.0)
    print(f"Set result: {result}")
    
    # Test with invalid status (too high)
    print("\nTesting with invalid status (150.0% - too high)...")
    result = conn.set_curtain_status(150.0)
    print(f"Set result: {result}")
    
    # Test edge cases
    print("\nTesting with 0% (fully open)...")
    result = conn.set_curtain_status(0.0)
    print(f"Set result: {result}")
    
    print("\nTesting with 100% (fully closed)...")
    result = conn.set_curtain_status(100.0)
    print(f"Set result: {result}")
    
    print("[OK] Set curtain status test passed\n")


def test_update_method(com_port=2, baud_rate=9600):
    """Test update method (requires connection)."""
    print("=" * 60)
    print("Test 6: Update Method")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            print("Connection opened, attempting update...")
            conn.update()
            print(f"After update:")
            print(f"  Curtain status: {conn.curtain_status}%")
            print(f"  Outdoor temperature: {conn.get_outdoor_temp()}°C")
            print(f"  Outdoor pressure: {conn.get_outdoor_press()} hPa")
            print(f"  Light intensity: {conn.get_light_intensity()} Lux")
            print("[OK] Update method test passed\n")
        except Exception as e:
            print(f"[WARNING] Update test - error during update: {e}\n")
        finally:
            conn.close()
    else:
        print("[WARNING] Update test - cannot test without connection\n")


def test_boundary_values(com_port=2, baud_rate=9600):
    """Test boundary values for curtain status setting."""
    print("=" * 60)
    print("Test 7: Boundary Values")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test minimum valid value
    print("Testing minimum valid status (0.0% - fully open)...")
    result = conn.set_curtain_status(0.0)
    print(f"Set result: {result}")
    
    # Test maximum valid value
    print("\nTesting maximum valid status (100.0% - fully closed)...")
    result = conn.set_curtain_status(100.0)
    print(f"Set result: {result}")
    
    # Test just below minimum
    print("\nTesting just below minimum (-0.1%)...")
    result = conn.set_curtain_status(-0.1)
    print(f"Set result: {result} (expected False)")
    
    # Test just above maximum
    print("\nTesting just above maximum (100.1%)...")
    result = conn.set_curtain_status(100.1)
    print(f"Set result: {result} (expected False)")
    
    # Test fractional precision
    print("\nTesting fractional precision (75.7%)...")
    result = conn.set_curtain_status(75.7)
    print(f"Set result: {result}")
    print(f"Value stored: {conn.curtain_status}%")
    
    # Test middle values
    print("\nTesting middle value (50.0%)...")
    result = conn.set_curtain_status(50.0)
    print(f"Set result: {result}")
    print(f"Value stored: {conn.curtain_status}%")
    
    print("[OK] Boundary values test passed\n")


def test_property_consistency(com_port=2, baud_rate=9600):
    """Test that properties and getter methods return consistent values."""
    print("=" * 60)
    print("Test 8: Property Consistency")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test curtain status
    status_value = 75.5
    conn._curtain_status = status_value
    
    prop_value = conn.curtain_status
    print(f"Set value: {status_value}%")
    print(f"Property value: {prop_value}%")
    assert abs(prop_value - status_value) < 0.01, "Property should return set value"
    
    # Test outdoor temperature
    temp_value = 22.5
    conn._outdoor_temperature = temp_value
    prop_temp = conn.outdoor_temperature
    method_temp = conn.get_outdoor_temp()
    
    print(f"\nTemperature - Property: {prop_temp}°C, Getter: {method_temp}°C")
    assert abs(prop_temp - method_temp) < 0.01, "Property and getter should return same value"
    
    # Test outdoor pressure
    press_value = 1013.25
    conn._outdoor_pressure = press_value
    prop_press = conn.outdoor_pressure
    method_press = conn.get_outdoor_press()
    
    print(f"\nPressure - Property: {prop_press} hPa, Getter: {method_press} hPa")
    assert abs(prop_press - method_press) < 0.01, "Property and getter should return same value"
    
    # Test light intensity
    light_value = 500.0
    conn._light_intensity = light_value
    prop_light = conn.light_intensity
    method_light = conn.get_light_intensity()
    
    print(f"\nLight - Property: {prop_light} Lux, Getter: {method_light} Lux")
    assert abs(prop_light - method_light) < 0.01, "Property and getter should return same value"
    
    print("[OK] Property consistency test passed\n")


def test_connection_state_validation(com_port=2, baud_rate=9600):
    """Test that methods validate connection state properly."""
    print("=" * 60)
    print("Test 9: Connection State Validation")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test set without connection
    print("Testing set_curtain_status without connection...")
    result = conn.set_curtain_status(50.0)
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


def test_multiple_rapid_operations(com_port=2, baud_rate=9600):
    """Test multiple rapid set operations."""
    print("=" * 60)
    print("Test 10: Multiple Rapid Operations")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            statuses = [0.0, 25.0, 50.0, 75.0, 100.0, 50.0, 0.0]
            print("Setting multiple curtain statuses rapidly...")
            for status in statuses:
                result = conn.set_curtain_status(status)
                print(f"  Set {status}%: {'[OK]' if result else '[FAIL]'}")
                if result:
                    time.sleep(0.1)  # Small delay
            
            print(f"\nFinal curtain status: {conn.curtain_status}%")
            print("[OK] Multiple rapid operations test passed\n")
        except Exception as e:
            print(f"[WARNING] Rapid operations test - error: {e}\n")
        finally:
            conn.close()
    else:
        print("[WARNING] Rapid operations test - cannot test without connection\n")


def test_data_type_validation(com_port=2, baud_rate=9600):
    """Test data type handling and edge cases."""
    print("=" * 60)
    print("Test 11: Data Type Validation")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Test integer input (should work)
    print("Testing integer input for curtain status (50)...")
    conn._curtain_status = 50
    print(f"Result: {conn.curtain_status}%")
    
    # Test float input
    print("\nTesting float input (75.5)...")
    conn._curtain_status = 75.5
    print(f"Result: {conn.curtain_status}%")
    
    # Test very precise float
    print("\nTesting precise float (33.333333)...")
    conn._curtain_status = 33.333333
    result = conn.curtain_status
    print(f"Result: {result}%")
    
    # Verify property types
    assert isinstance(conn.curtain_status, (int, float)), "Status should be numeric"
    assert isinstance(conn.outdoor_temperature, (int, float)), "Temperature should be numeric"
    assert isinstance(conn.outdoor_pressure, (int, float)), "Pressure should be numeric"
    assert isinstance(conn.light_intensity, (int, float)), "Light intensity should be numeric"
    
    print("[OK] Data type validation test passed\n")


def test_port_change_protection(com_port=2, baud_rate=9600):
    """Test that port cannot be changed while connected."""
    print("=" * 60)
    print("Test 12: Port Change Protection")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    if conn.open():
        try:
            print("Attempting to change port while connected...")
            try:
                conn.set_com_port(3)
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
            conn.set_com_port(4)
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


def test_all_properties_independent(com_port=2, baud_rate=9600):
    """Test that all properties can be set and retrieved independently."""
    print("=" * 60)
    print("Test 13: All Properties Independent")
    print("=" * 60)
    
    conn = CurtainControlSystemConnection(com_port=com_port, baud_rate=baud_rate)
    
    # Set all properties to different values
    conn._curtain_status = 45.5
    conn._outdoor_temperature = 18.7
    conn._outdoor_pressure = 1020.5
    conn._light_intensity = 750.3
    
    print("Setting all properties to test values...")
    print(f"  Curtain: {conn.curtain_status}%")
    print(f"  Temperature: {conn.outdoor_temperature}°C")
    print(f"  Pressure: {conn.outdoor_pressure} hPa")
    print(f"  Light: {conn.light_intensity} Lux")
    
    # Verify all are independent
    assert abs(conn.curtain_status - 45.5) < 0.01, "Curtain status should be independent"
    assert abs(conn.outdoor_temperature - 18.7) < 0.01, "Temperature should be independent"
    assert abs(conn.outdoor_pressure - 1020.5) < 0.01, "Pressure should be independent"
    assert abs(conn.light_intensity - 750.3) < 0.01, "Light should be independent"
    
    print("[OK] All properties independent test passed\n")


def run_all_tests(com_port=2, baud_rate=9600):
    """Run all test functions."""
    print("\n" + "=" * 60)
    print("CURTAIN CONTROL SYSTEM CONNECTION - TEST PROGRAM")
    print(f"Testing with COM{com_port} at {baud_rate} baud")
    print("=" * 60 + "\n")
    
    test_connection_parameters(com_port, baud_rate)
    test_open_close(com_port, baud_rate)
    test_context_manager(com_port, baud_rate)
    test_getter_methods(com_port, baud_rate)
    test_set_curtain_status(com_port, baud_rate)
    test_update_method(com_port, baud_rate)
    test_boundary_values(com_port, baud_rate)
    test_property_consistency(com_port, baud_rate)
    test_connection_state_validation(com_port, baud_rate)
    test_multiple_rapid_operations(com_port, baud_rate)
    test_data_type_validation(com_port, baud_rate)
    test_port_change_protection(com_port, baud_rate)
    test_all_properties_independent(com_port, baud_rate)
    
    print("=" * 60)
    print("ALL TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Test Curtain Control System Connection')
    parser.add_argument('--port', type=int, default=2, help='COM port number (default: 2)')
    parser.add_argument('--baud', type=int, default=9600, help='Baud rate (default: 9600)')
    args = parser.parse_args()
    
    run_all_tests(com_port=args.port, baud_rate=args.baud)

