"""
Home Automation System - PC Application

A GUI application for managing and monitoring the home automation system
consisting of Air Conditioner System and Curtain Control System.
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time

# Add parent directory to path to import api
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.air_conditioner_connection import AirConditionerSystemConnection
from api.curtain_control_connection import CurtainControlSystemConnection


class HomeAutomationApp:
    """Main application class for home automation system."""
    
    def __init__(self, root):
        """Initialize the application."""
        self.root = root
        self.root.title("Home Automation System")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)  # Minimum window size for responsiveness
        self.root.configure(bg='#1e1e1e')
        
        # Connections
        self.ac_connection = None
        self.cc_connection = None
        
        # Update thread
        self.update_thread = None
        self.running = False
        
        # Create UI
        self.create_widgets()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Create and layout all UI widgets."""
        # Configure ttk styles for dark mode
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TCombobox', fieldbackground='#3b3b3b', background='#3b3b3b', foreground='#ffffff', borderwidth=1, arrowcolor='#ffffff')
        style.map('TCombobox', fieldbackground=[('readonly', '#3b3b3b')], foreground=[('readonly', '#ffffff')])
        
        # Title frame
        title_frame = tk.Frame(self.root, bg='#1a1a1a', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="🏠 Home Automation System",
            font=('Arial', 20, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#1e1e1e')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Connection settings frame
        conn_frame = tk.LabelFrame(
            main_container,
            text="Connection Settings",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff',
            padx=10,
            pady=10
        )
        conn_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Scan ports button
        scan_btn = tk.Button(
            conn_frame,
            text="🔍 Scan Available Ports",
            command=self.scan_ports,
            bg='#16a085',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=10,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#138d75',
            activeforeground='#FFFFFF'
        )
        scan_btn.pack(pady=(0, 10))
        
        # AC Connection settings
        ac_frame = tk.Frame(conn_frame, bg='#2b2b2b')
        ac_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(ac_frame, text="Air Conditioner (Board #1):", font=('Arial', 10), bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=10)
        tk.Label(ac_frame, text="COM Port:", bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.ac_port_var = tk.StringVar(value="1")
        ac_port_entry = tk.Entry(ac_frame, textvariable=self.ac_port_var, width=5, bg='#3b3b3b', fg='#ffffff', insertbackground='#ffffff', relief=tk.FLAT)
        ac_port_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(ac_frame, text="Baud Rate:", bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.ac_baud_var = tk.StringVar(value="9600")
        ac_baud_combo = ttk.Combobox(ac_frame, textvariable=self.ac_baud_var, width=8, values=["9600", "19200", "38400", "57600", "115200"])
        ac_baud_combo.pack(side=tk.LEFT, padx=5)
        
        self.ac_connect_btn = tk.Button(
            ac_frame,
            text="Connect",
            command=self.connect_ac,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2c3e50',
            activeforeground='#FFFFFF'
        )
        self.ac_connect_btn.pack(side=tk.LEFT, padx=(20, 10))
        
        self.ac_status_label = tk.Label(ac_frame, text="● Disconnected", fg='#ff6b6b', bg='#2b2b2b', font=('Arial', 9))
        self.ac_status_label.pack(side=tk.LEFT, padx=10)
        
        # CC Connection settings
        cc_frame = tk.Frame(conn_frame, bg='#2b2b2b')
        cc_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(cc_frame, text="Curtain Control (Board #2):", font=('Arial', 10), bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=10)
        tk.Label(cc_frame, text="COM Port:", bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.cc_port_var = tk.StringVar(value="2")
        cc_port_entry = tk.Entry(cc_frame, textvariable=self.cc_port_var, width=5, bg='#3b3b3b', fg='#ffffff', insertbackground='#ffffff', relief=tk.FLAT)
        cc_port_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(cc_frame, text="Baud Rate:", bg='#2b2b2b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.cc_baud_var = tk.StringVar(value="9600")
        cc_baud_combo = ttk.Combobox(cc_frame, textvariable=self.cc_baud_var, width=8, values=["9600", "19200", "38400", "57600", "115200"])
        cc_baud_combo.pack(side=tk.LEFT, padx=5)
        
        self.cc_connect_btn = tk.Button(
            cc_frame,
            text="Connect",
            command=self.connect_cc,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2c3e50',
            activeforeground='#FFFFFF'
        )
        self.cc_connect_btn.pack(side=tk.LEFT, padx=(20, 10))
        
        self.cc_status_label = tk.Label(cc_frame, text="● Disconnected", fg='#ff6b6b', bg='#2b2b2b', font=('Arial', 9))
        self.cc_status_label.pack(side=tk.LEFT, padx=10)
        
        # Test Mode button
        test_frame = tk.Frame(conn_frame, bg='#2b2b2b')
        test_frame.pack(fill=tk.X, pady=5)
        
        test_mode_btn = tk.Button(
            test_frame,
            text="Test Mode",
            command=self.show_test_menu,
            bg='#e67e22',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#d35400',
            activeforeground='#FFFFFF'
        )
        test_mode_btn.pack(side=tk.LEFT, padx=10)
        
        # Menu frame
        menu_frame = tk.LabelFrame(
            main_container,
            text="Main Menu",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff',
            padx=10,
            pady=10
        )
        menu_frame.pack(fill=tk.X, pady=(0, 20))
        
        menu_buttons_frame = tk.Frame(menu_frame, bg='#2b2b2b')
        menu_buttons_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.ac_menu_btn = tk.Button(
            menu_buttons_frame,
            text="1. Air Conditioner",
            command=self.show_ac_menu,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            state=tk.DISABLED,
            activebackground='#2c3e50',
            activeforeground='#FFFFFF',
            disabledforeground='#95a5a6'
        )
        self.ac_menu_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.BOTH)
        
        self.cc_menu_btn = tk.Button(
            menu_buttons_frame,
            text="2. Curtain Control",
            command=self.show_cc_menu,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            state=tk.DISABLED,
            activebackground='#2c3e50',
            activeforeground='#FFFFFF',
            disabledforeground='#95a5a6'
        )
        self.cc_menu_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.BOTH)
        
        exit_btn = tk.Button(
            menu_buttons_frame,
            text="3. Exit",
            command=self.on_closing,
            bg='#c0392b',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=20,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#a93226',
            activeforeground='#FFFFFF'
        )
        exit_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.BOTH)
        
        # Content area (for displaying system information)
        self.content_frame = tk.Frame(main_container, bg='#2b2b2b', relief=tk.SUNKEN, bd=2)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Initial message
        self.show_welcome_message()
    
    def show_welcome_message(self):
        """Show welcome message in content area."""
        self.clear_content()
        welcome_label = tk.Label(
            self.content_frame,
            text="Welcome to Home Automation System\n\nPlease connect to the boards to begin.",
            font=('Arial', 14),
            bg='#2b2b2b',
            fg='#b0b0b0'
        )
        welcome_label.pack(expand=True)
    
    def clear_content(self):
        """Clear the content frame."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def scan_ports(self):
        """Scan and display available serial ports."""
        available_ports = AirConditionerSystemConnection.list_available_ports()
        
        if not available_ports:
            messagebox.showinfo(
                "Available Ports",
                "No serial ports detected.\n\nMake sure:\n- PICSimLab is running\n- Virtual serial port driver is installed (com0com for Windows)"
            )
            return
        
        # Create dialog to show ports
        dialog = tk.Toplevel(self.root)
        dialog.title("Available Serial Ports")
        dialog.geometry("400x300")
        dialog.configure(bg='#2b2b2b')
        dialog.transient(self.root)
        
        tk.Label(
            dialog,
            text="Available Serial Ports:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        ).pack(pady=10)
        
        # Listbox with ports
        listbox_frame = tk.Frame(dialog, bg='#2b2b2b')
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(
            listbox_frame,
            font=('Courier', 10),
            bg='#1e1e1e',
            fg='#e0e0e0',
            yscrollcommand=scrollbar.set,
            selectbackground='#3498db'
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for port_name, description in available_ports:
            listbox.insert(tk.END, f"{port_name:15} - {description}")
        
        # Close button
        tk.Button(
            dialog,
            text="Close",
            command=dialog.destroy,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2'
        ).pack(pady=10)
    
    def connect_ac(self):
        """Connect to Air Conditioner board."""
        try:
            if self.ac_connection and self.ac_connection.is_connected:
                # Disconnect
                self.ac_connection.close()
                self.ac_connection = None
                self.ac_connect_btn.config(text="Connect", bg='#34495e', fg='#FFFFFF')
                self.ac_status_label.config(text="● Disconnected", fg='#ff6b6b')
                self.ac_menu_btn.config(state=tk.DISABLED)
                messagebox.showinfo("Disconnected", "Disconnected from Air Conditioner board")
            else:
                # Connect
                port = int(self.ac_port_var.get())
                baud = int(self.ac_baud_var.get())
                
                # Check if port exists first
                if not AirConditionerSystemConnection.port_exists(port):
                    available_ports = AirConditionerSystemConnection.list_available_ports()
                    port_list = ", ".join([p[0] for p in available_ports]) if available_ports else "None"
                    messagebox.showerror(
                        "Port Not Found",
                        f"COM{port} not found.\n\nAvailable ports:\n{port_list if port_list else 'No serial ports detected.'}\n\nPlease check:\n- PICSimLab is running\n- Virtual serial port is configured\n- Port number is correct"
                    )
                    return
                
                self.ac_connection = AirConditionerSystemConnection(com_port=port, baud_rate=baud)
                
                if self.ac_connection.open():
                    self.ac_connect_btn.config(text="Disconnect", bg='#c0392b', activebackground='#a93226', fg='#FFFFFF')
                    self.ac_status_label.config(text="● Connected", fg='#51cf66')
                    self.ac_menu_btn.config(state=tk.NORMAL, fg='#FFFFFF')
                    messagebox.showinfo("Connected", f"Connected to Air Conditioner board on COM{port}")
                    self.start_update_thread()
                else:
                    error_msg = self.ac_connection.last_error or "Unknown error"
                    
                    # Check if it's a permission/access denied error
                    if "PermissionError" in error_msg or "Access" in error_msg or "Erişim" in error_msg:
                        detailed_msg = (
                            f"Failed to connect to COM{port}.\n\n"
                            f"Error: {error_msg}\n\n"
                            "SOLUTION: You need to use Virtual Serial Port software!\n\n"
                            "PICSimLab is using COM1 directly, so Python cannot open it.\n\n"
                            "Steps to fix:\n"
                            "1. Install com0com (Virtual Serial Port):\n"
                            "   https://sourceforge.net/projects/com0com/\n"
                            "2. Create a port pair (e.g., COM1 <-> COM2)\n"
                            "3. Configure PICSimLab to use COM1\n"
                            "4. Use COM2 in this Python application\n\n"
                            "Alternative: Check PICSimLab UART module settings\n"
                            "to see which port it's actually using."
                        )
                    else:
                        detailed_msg = (
                            f"Failed to connect to COM{port}.\n\n"
                            f"Error: {error_msg}\n\n"
                            "Possible reasons:\n"
                            "- Port is already in use\n"
                            "- Permission denied (try running as administrator)\n"
                            "- PICSimLab not running or port not configured\n"
                            "- Wrong baud rate\n"
                            "- Virtual serial port software not installed"
                        )
                    
                    messagebox.showerror("Connection Failed", detailed_msg)
                    self.ac_connection = None
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid port number and baud rate")
        except Exception as e:
            messagebox.showerror("Error", f"Connection error: {str(e)}")
    
    def connect_cc(self):
        """Connect to Curtain Control board."""
        try:
            if self.cc_connection and self.cc_connection.is_connected:
                # Disconnect
                self.cc_connection.close()
                self.cc_connection = None
                self.cc_connect_btn.config(text="Connect", bg='#34495e', fg='#FFFFFF')
                self.cc_status_label.config(text="● Disconnected", fg='#ff6b6b')
                self.cc_menu_btn.config(state=tk.DISABLED)
                messagebox.showinfo("Disconnected", "Disconnected from Curtain Control board")
            else:
                # Connect
                port = int(self.cc_port_var.get())
                baud = int(self.cc_baud_var.get())
                
                # Check if port exists first
                if not CurtainControlSystemConnection.port_exists(port):
                    available_ports = CurtainControlSystemConnection.list_available_ports()
                    port_list = ", ".join([p[0] for p in available_ports]) if available_ports else "None"
                    messagebox.showerror(
                        "Port Not Found",
                        f"COM{port} not found.\n\nAvailable ports:\n{port_list if port_list else 'No serial ports detected.'}\n\nPlease check:\n- PICSimLab is running\n- Virtual serial port is configured\n- Port number is correct"
                    )
                    return
                
                self.cc_connection = CurtainControlSystemConnection(com_port=port, baud_rate=baud)
                
                if self.cc_connection.open():
                    self.cc_connect_btn.config(text="Disconnect", bg='#c0392b', activebackground='#a93226', fg='#FFFFFF')
                    self.cc_status_label.config(text="● Connected", fg='#51cf66')
                    self.cc_menu_btn.config(state=tk.NORMAL, fg='#FFFFFF')
                    messagebox.showinfo("Connected", f"Connected to Curtain Control board on COM{port}")
                    self.start_update_thread()
                else:
                    messagebox.showerror(
                        "Connection Failed",
                        f"Failed to connect to COM{port}.\n\nPossible reasons:\n- Port is already in use\n- Permission denied (try running as administrator)\n- PICSimLab not running\n- Wrong baud rate"
                    )
                    self.cc_connection = None
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid port number and baud rate")
        except Exception as e:
            messagebox.showerror("Error", f"Connection error: {str(e)}")
    
    def start_update_thread(self):
        """Start background thread for updating data."""
        if not self.running:
            self.running = True
            self.update_thread = threading.Thread(target=self.update_loop, daemon=True)
            self.update_thread.start()
    
    def update_loop(self):
        """Background update loop."""
        while self.running:
            try:
                if self.ac_connection and self.ac_connection.is_connected:
                    self.ac_connection.update()
                if self.cc_connection and self.cc_connection.is_connected:
                    self.cc_connection.update()
                time.sleep(1)  # Update every second
            except Exception as e:
                print(f"Update error: {e}")
                time.sleep(1)
    
    def show_ac_menu(self):
        """Show Air Conditioner menu."""
        if not self.ac_connection or not self.ac_connection.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to Air Conditioner board first")
            return
        
        self.clear_content()
        
        # Title - smaller
        title = tk.Label(
            self.content_frame,
            text="Air Conditioner Control",
            font=('Arial', 14, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title.pack(pady=(10, 5))
        
        # Current parameters frame
        params_frame = tk.LabelFrame(
            self.content_frame,
            text="Current Parameters",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=15,
            pady=10
        )
        params_frame.pack(fill=tk.X, padx=20, pady=(5, 10))
        
        # Parameter labels - more compact
        self.ac_ambient_label = tk.Label(
            params_frame,
            text="Home Ambient Temperature: --.- °C",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.ac_ambient_label.pack(fill=tk.X, pady=3)
        
        self.ac_desired_label = tk.Label(
            params_frame,
            text="Home Desired Temperature: --.- °C",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.ac_desired_label.pack(fill=tk.X, pady=3)
        
        self.ac_fan_label = tk.Label(
            params_frame,
            text="Fan Speed: --- rps",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.ac_fan_label.pack(fill=tk.X, pady=3)
        
        # Separator
        separator = tk.Frame(params_frame, height=1, bg='#555555')
        separator.pack(fill=tk.X, pady=8)
        
        # Connection info - more compact
        conn_info_frame = tk.Frame(params_frame, bg='#3b3b3b')
        conn_info_frame.pack(fill=tk.X, pady=3)
        
        tk.Label(
            conn_info_frame,
            text=f"Connection Port: COM{self.ac_connection.com_port}",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#b0b0b0',
            anchor='w'
        ).pack(fill=tk.X)
        
        tk.Label(
            conn_info_frame,
            text=f"Connection Baudrate: {self.ac_connection.baud_rate}",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#b0b0b0',
            anchor='w'
        ).pack(fill=tk.X, pady=(3, 0))
        
        # Menu options - more compact
        menu_frame = tk.LabelFrame(
            self.content_frame,
            text="MENU",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=15,
            pady=10
        )
        menu_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Set temperature button - smaller padding
        set_temp_btn = tk.Button(
            menu_frame,
            text="1. Enter the desired temperature",
            command=self.set_desired_temperature,
            bg='#3498db',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2980b9',
            activeforeground='#FFFFFF'
        )
        set_temp_btn.pack(pady=4, fill=tk.X)
        
        # Refresh button
        refresh_ac_btn = tk.Button(
            menu_frame,
            text="2. Refresh",
            command=self.refresh_ac_display,
            bg='#27ae60',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#229954',
            activeforeground='#FFFFFF'
        )
        refresh_ac_btn.pack(pady=4, fill=tk.X)
        
        # Go Back button - smaller padding
        go_back_btn = tk.Button(
            menu_frame,
            text="3. Go Back",
            command=self.show_welcome_message,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2c3e50',
            activeforeground='#FFFFFF'
        )
        go_back_btn.pack(pady=4, fill=tk.X)
        
        # Start updating display
        self.update_ac_display()
    
    def refresh_ac_display(self):
        """Manually refresh Air Conditioner display values."""
        if self.ac_connection and self.ac_connection.is_connected:
            try:
                # Fetch fresh data from the board (non-blocking)
                def update_data():
                    try:
                        self.ac_connection.update()
                        # Use properties to get the updated values
                        ambient = self.ac_connection.ambient_temperature
                        desired = self.ac_connection.desired_temperature
                        fan_speed = self.ac_connection.fan_speed
                        
                        self.ac_ambient_label.config(text=f"Home Ambient Temperature: {ambient:.1f} °C")
                        self.ac_desired_label.config(text=f"Home Desired Temperature: {desired:.1f} °C")
                        self.ac_fan_label.config(text=f"Fan Speed: {fan_speed:3d} rps")
                    except Exception:
                        pass
                
                # Run in a thread to prevent blocking
                threading.Thread(target=update_data, daemon=True).start()
            except Exception:
                pass
    
    def update_ac_display(self):
        """Update Air Conditioner display values."""
        if self.ac_connection and self.ac_connection.is_connected:
            try:
                # Fetch fresh data from the board (non-blocking)
                # Use after() to run in background to prevent freezing
                def update_data():
                    try:
                        self.ac_connection.update()
                        # Use properties to get the updated values (no need to read from board again after update())
                        ambient = self.ac_connection.ambient_temperature
                        desired = self.ac_connection.desired_temperature
                        fan_speed = self.ac_connection.fan_speed
                        
                        self.ac_ambient_label.config(text=f"Home Ambient Temperature: {ambient:.1f} °C")
                        self.ac_desired_label.config(text=f"Home Desired Temperature: {desired:.1f} °C")
                        self.ac_fan_label.config(text=f"Fan Speed: {fan_speed:3d} rps")
                    except Exception:
                        # Connection may have been lost
                        pass
                
                # Run in a thread to prevent blocking
                threading.Thread(target=update_data, daemon=True).start()
            except Exception:
                pass
        
        # Schedule next update
        if self.running:
            self.root.after(1000, self.update_ac_display)
    
    def set_desired_temperature(self):
        """Show dialog to set desired temperature."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Desired Temperature")
        dialog.geometry("350x150")
        dialog.configure(bg='#2b2b2b')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(
            dialog,
            text="Enter Desired Temperature (°C):",
            font=('Arial', 11),
            bg='#2b2b2b',
            fg='#e0e0e0'
        ).pack(pady=20)
        
        temp_var = tk.StringVar()
        temp_entry = tk.Entry(
            dialog,
            textvariable=temp_var,
            font=('Arial', 12),
            width=15,
            justify=tk.CENTER,
            bg='#3b3b3b',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        temp_entry.pack(pady=10)
        temp_entry.focus()
        
        def confirm():
            try:
                input_str = temp_var.get().strip()
                if not input_str:
                    messagebox.showerror("Invalid Input", "Please enter a temperature value")
                    return
                
                temp = float(input_str)
                
                # Check range before sending to API
                if temp < 10.0 or temp > 50.0:
                    messagebox.showerror("Range Error", f"Temperature must be between 10.0°C and 50.0°C\nYou entered: {temp}°C")
                    return
                
                if self.ac_connection.set_desired_temp(temp):
                    messagebox.showinfo("Success", f"Desired temperature set to {temp}°C")
                    dialog.destroy()
                    # Schedule immediate update after a delay to let board process
                    # Use after() instead of sleep() to avoid blocking GUI thread
                    def refresh_display():
                        if self.ac_connection and self.ac_connection.is_connected:
                            try:
                                # Update all values from board (this will refresh fan speed and desired temp)
                                self.ac_connection.update()
                                # Use properties to get the updated values (no need to read from board again)
                                ambient = self.ac_connection.ambient_temperature
                                desired = self.ac_connection.desired_temperature
                                fan_speed = self.ac_connection.fan_speed
                                
                                # Update the labels immediately with new values
                                self.ac_ambient_label.config(text=f"Home Ambient Temperature: {ambient:.1f} °C")
                                self.ac_desired_label.config(text=f"Home Desired Temperature: {desired:.1f} °C")
                                self.ac_fan_label.config(text=f"Fan Speed: {fan_speed:3d} rps")
                            except Exception:
                                pass
                    # Schedule update after 500ms to allow board to process new temperature and calculate fan speed
                    # Increased delay to ensure board has time to process set commands
                    self.root.after(500, refresh_display)
                else:
                    messagebox.showerror("Error", "Failed to set temperature. Please check the connection.")
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number (e.g., 25.5 or 30)")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='#2b2b2b')
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="OK",
            command=confirm,
            bg='#27ae60',
            fg='#FFFFFF',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#229954',
            activeforeground='#FFFFFF'
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            bg='#95a5a6',
            fg='#FFFFFF',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#7f8c8d',
            activeforeground='#FFFFFF'
        ).pack(side=tk.LEFT, padx=5)
        
        temp_entry.bind('<Return>', lambda e: confirm())
    
    def show_cc_menu(self):
        """Show Curtain Control menu."""
        if not self.cc_connection or not self.cc_connection.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to Curtain Control board first")
            return
        
        self.clear_content()
        
        # Title - smaller
        title = tk.Label(
            self.content_frame,
            text="Curtain Control",
            font=('Arial', 14, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title.pack(pady=(10, 5))
        
        # Current parameters frame
        params_frame = tk.LabelFrame(
            self.content_frame,
            text="Current Parameters",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=15,
            pady=10
        )
        params_frame.pack(fill=tk.X, padx=20, pady=(5, 10))
        
        # Parameter labels - more compact
        self.cc_temp_label = tk.Label(
            params_frame,
            text="Outdoor Temperature: --.- °C",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.cc_temp_label.pack(fill=tk.X, pady=3)
        
        self.cc_press_label = tk.Label(
            params_frame,
            text="Outdoor Pressure: ---.- hPa",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.cc_press_label.pack(fill=tk.X, pady=3)
        
        self.cc_curtain_label = tk.Label(
            params_frame,
            text="Curtain Status: --.- %",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.cc_curtain_label.pack(fill=tk.X, pady=3)
        
        self.cc_light_label = tk.Label(
            params_frame,
            text="Light Intensity: ---.- Lux",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#e0e0e0',
            anchor='w'
        )
        self.cc_light_label.pack(fill=tk.X, pady=3)
        
        # Separator
        separator = tk.Frame(params_frame, height=1, bg='#555555')
        separator.pack(fill=tk.X, pady=8)
        
        # Connection info - more compact
        conn_info_frame = tk.Frame(params_frame, bg='#3b3b3b')
        conn_info_frame.pack(fill=tk.X, pady=3)
        
        tk.Label(
            conn_info_frame,
            text=f"Connection Port: COM{self.cc_connection.com_port}",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#b0b0b0',
            anchor='w'
        ).pack(fill=tk.X)
        
        tk.Label(
            conn_info_frame,
            text=f"Connection Baudrate: {self.cc_connection.baud_rate}",
            font=('Arial', 9),
            bg='#3b3b3b',
            fg='#b0b0b0',
            anchor='w'
        ).pack(fill=tk.X, pady=(3, 0))
        
        # Menu options - more compact
        menu_frame = tk.LabelFrame(
            self.content_frame,
            text="MENU",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=15,
            pady=10
        )
        menu_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Set curtain status button - smaller padding
        set_curtain_btn = tk.Button(
            menu_frame,
            text="1. Enter the desired curtain status",
            command=self.set_desired_curtain,
            bg='#9b59b6',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#8e44ad',
            activeforeground='#FFFFFF'
        )
        set_curtain_btn.pack(pady=4, fill=tk.X)
        
        # Refresh button
        refresh_cc_btn = tk.Button(
            menu_frame,
            text="2. Refresh",
            command=self.refresh_cc_display,
            bg='#27ae60',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#229954',
            activeforeground='#FFFFFF'
        )
        refresh_cc_btn.pack(pady=4, fill=tk.X)
        
        # Go Back button - smaller padding
        go_back_btn = tk.Button(
            menu_frame,
            text="3. Go Back",
            command=self.show_welcome_message,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 9, 'bold'),
            padx=15,
            pady=6,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2c3e50',
            activeforeground='#FFFFFF'
        )
        go_back_btn.pack(pady=4, fill=tk.X)
        
        # Start updating display
        self.update_cc_display()
    
    def refresh_cc_display(self):
        """Manually refresh Curtain Control display values."""
        if self.cc_connection and self.cc_connection.is_connected:
            try:
                # Fetch fresh data from the board (non-blocking)
                def update_data():
                    try:
                        self.cc_connection.update()
                        # Use properties to get the updated values
                        temp = self.cc_connection.outdoor_temperature
                        press = self.cc_connection.outdoor_pressure
                        curtain = self.cc_connection.curtain_status
                        light = self.cc_connection.light_intensity
                        
                        self.cc_temp_label.config(text=f"Outdoor Temperature: {temp:.1f} °C")
                        self.cc_press_label.config(text=f"Outdoor Pressure: {press:.1f} hPa")
                        self.cc_curtain_label.config(text=f"Curtain Status: {curtain:.1f} %")
                        self.cc_light_label.config(text=f"Light Intensity: {light:.1f} Lux")
                    except Exception:
                        pass
                
                # Run in a thread to prevent blocking
                threading.Thread(target=update_data, daemon=True).start()
            except Exception:
                pass
    
    def update_cc_display(self):
        """Update Curtain Control display values."""
        if self.cc_connection and self.cc_connection.is_connected:
            try:
                # Fetch fresh data from the board (non-blocking)
                # Use after() to run in background to prevent freezing
                def update_data():
                    try:
                        self.cc_connection.update()
                        # Use properties to get the updated values (no need to read from board again after update())
                        temp = self.cc_connection.outdoor_temperature
                        press = self.cc_connection.outdoor_pressure
                        curtain = self.cc_connection.curtain_status
                        light = self.cc_connection.light_intensity
                        
                        self.cc_temp_label.config(text=f"Outdoor Temperature: {temp:.1f} °C")
                        self.cc_press_label.config(text=f"Outdoor Pressure: {press:.1f} hPa")
                        self.cc_curtain_label.config(text=f"Curtain Status: {curtain:.1f} %")
                        self.cc_light_label.config(text=f"Light Intensity: {light:.1f} Lux")
                    except Exception:
                        # Connection may have been lost
                        pass
                
                # Run in a thread to prevent blocking
                threading.Thread(target=update_data, daemon=True).start()
            except Exception:
                pass
        
        # Schedule next update - increased interval for polling-based board
        # Board2 uses polling, needs more time between updates
        if self.running:
            self.root.after(2000, self.update_cc_display)  # Increased to 2 seconds
    
    def set_desired_curtain(self):
        """Show dialog to set desired curtain status."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Desired Curtain Status")
        dialog.geometry("350x150")
        dialog.configure(bg='#2b2b2b')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(
            dialog,
            text="Enter Desired Curtain Status (%):",
            font=('Arial', 11),
            bg='#2b2b2b',
            fg='#e0e0e0'
        ).pack(pady=20)
        
        curtain_var = tk.StringVar()
        curtain_entry = tk.Entry(
            dialog,
            textvariable=curtain_var,
            font=('Arial', 12),
            width=15,
            justify=tk.CENTER,
            bg='#3b3b3b',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        curtain_entry.pack(pady=10)
        curtain_entry.focus()
        
        def confirm():
            try:
                input_str = curtain_var.get().strip()
                if not input_str:
                    messagebox.showerror("Invalid Input", "Please enter a curtain status value")
                    return
                
                status = float(input_str)
                
                # Check range before sending to API
                if status < 0.0 or status > 100.0:
                    messagebox.showerror("Range Error", f"Curtain status must be between 0.0% and 100.0%\nYou entered: {status}%")
                    return
                
                if self.cc_connection.set_curtain_status(status):
                    messagebox.showinfo("Success", f"Desired curtain status set to {status}%")
                    dialog.destroy()
                else:
                    messagebox.showerror("Error", "Failed to set curtain status. Please check the connection.")
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number (e.g., 50.0 or 75)")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='#2b2b2b')
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="OK",
            command=confirm,
            bg='#27ae60',
            fg='#FFFFFF',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#229954',
            activeforeground='#FFFFFF'
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            bg='#95a5a6',
            fg='#FFFFFF',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#7f8c8d',
            activeforeground='#FFFFFF'
        ).pack(side=tk.LEFT, padx=5)
        
        curtain_entry.bind('<Return>', lambda e: confirm())
    
    def show_test_menu(self):
        """Show Test Mode menu interface."""
        self.clear_content()
        
        # Title
        title = tk.Label(
            self.content_frame,
            text="Test Mode - API Testing",
            font=('Arial', 16, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title.pack(pady=20)
        
        # Description
        desc_label = tk.Label(
            self.content_frame,
            text="Configure test parameters and select a test to run",
            font=('Arial', 11),
            bg='#2b2b2b',
            fg='#b0b0b0'
        )
        desc_label.pack(pady=(0, 10))
        
        # Test parameters frame
        params_frame = tk.LabelFrame(
            self.content_frame,
            text="Test Parameters",
            font=('Arial', 11, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=20,
            pady=12
        )
        params_frame.pack(fill=tk.X, padx=50, pady=(0, 10))
        
        # Air Conditioner parameters
        ac_params_frame = tk.Frame(params_frame, bg='#3b3b3b')
        ac_params_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(
            ac_params_frame,
            text="Air Conditioner (Board #1):",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Label(ac_params_frame, text="COM Port:", bg='#3b3b3b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.test_ac_port_var = tk.StringVar(value="1")
        test_ac_port_entry = tk.Entry(
            ac_params_frame,
            textvariable=self.test_ac_port_var,
            width=5,
            bg='#4a627a',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        test_ac_port_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(ac_params_frame, text="Baud Rate:", bg='#3b3b3b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.test_ac_baud_var = tk.StringVar(value="9600")
        test_ac_baud_combo = ttk.Combobox(
            ac_params_frame,
            textvariable=self.test_ac_baud_var,
            width=8,
            values=["9600", "19200", "38400", "57600", "115200"]
        )
        test_ac_baud_combo.pack(side=tk.LEFT, padx=5)
        
        # Curtain Control parameters
        cc_params_frame = tk.Frame(params_frame, bg='#3b3b3b')
        cc_params_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            cc_params_frame,
            text="Curtain Control (Board #2):",
            font=('Arial', 10, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff'
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Label(cc_params_frame, text="COM Port:", bg='#3b3b3b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.test_cc_port_var = tk.StringVar(value="2")
        test_cc_port_entry = tk.Entry(
            cc_params_frame,
            textvariable=self.test_cc_port_var,
            width=5,
            bg='#4a627a',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        test_cc_port_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(cc_params_frame, text="Baud Rate:", bg='#3b3b3b', fg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        self.test_cc_baud_var = tk.StringVar(value="9600")
        test_cc_baud_combo = ttk.Combobox(
            cc_params_frame,
            textvariable=self.test_cc_baud_var,
            width=8,
            values=["9600", "19200", "38400", "57600", "115200"]
        )
        test_cc_baud_combo.pack(side=tk.LEFT, padx=5)
        
        # Test menu frame
        test_menu_frame = tk.LabelFrame(
            self.content_frame,
            text="Test Menu",
            font=('Arial', 11, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=30,
            pady=15
        )
        test_menu_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=(0, 20))
        
        # Test buttons
        test_ac_btn = tk.Button(
            test_menu_frame,
            text="1. Test Air Conditioner API",
            command=lambda: self.run_test_with_menu('air_conditioner'),
            bg='#3498db',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=30,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2980b9',
            activeforeground='#FFFFFF'
        )
        test_ac_btn.pack(pady=6, fill=tk.X)
        
        test_cc_btn = tk.Button(
            test_menu_frame,
            text="2. Test Curtain Control API",
            command=lambda: self.run_test_with_menu('curtain_control'),
            bg='#9b59b6',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=30,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#8e44ad',
            activeforeground='#FFFFFF'
        )
        test_cc_btn.pack(pady=6, fill=tk.X)
        
        test_all_btn = tk.Button(
            test_menu_frame,
            text="3. Run All Tests",
            command=lambda: self.run_test_with_menu('all'),
            bg='#e67e22',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=30,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#d35400',
            activeforeground='#FFFFFF'
        )
        test_all_btn.pack(pady=6, fill=tk.X)
        
        # Return button
        return_btn = tk.Button(
            test_menu_frame,
            text="4. Return to Main Menu",
            command=self.show_welcome_message,
            bg='#7f8c8d',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=30,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#6c7a89',
            activeforeground='#FFFFFF'
        )
        return_btn.pack(pady=(6, 0), fill=tk.X)
    
    def run_test_with_menu(self, test_type):
        """Run tests and display results in menu format."""
        import subprocess
        import sys
        
        self.clear_content()
        
        # Title
        title = tk.Label(
            self.content_frame,
            text="Test Results",
            font=('Arial', 16, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title.pack(pady=20)
        
        # Container for results and buttons
        content_container = tk.Frame(self.content_frame, bg='#2b2b2b')
        content_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        # Results frame
        results_frame = tk.LabelFrame(
            content_container,
            text="Test Results",
            font=('Arial', 11, 'bold'),
            bg='#3b3b3b',
            fg='#ffffff',
            padx=20,
            pady=15
        )
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Results display with scrollbar
        text_frame = tk.Frame(results_frame, bg='#3b3b3b')
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        results_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=('Arial', 10),
            bg='#1e1e1e',
            fg='#e0e0e0',
            padx=15,
            pady=10,
            relief=tk.SUNKEN,
            bd=2,
            yscrollcommand=scrollbar.set,
            insertbackground='#ffffff'
        )
        results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=results_text.yview)
        
        def append_result(text, status="info"):
            """Append text with color coding."""
            results_text.insert(tk.END, text)
            results_text.see(tk.END)
            self.root.update()
        
        def run_single_test(script_name, test_name, com_port=None, baud_rate=None):
            """Run a single test and return results."""
            script_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'tests',
                script_name
            )
            
            append_result(f"\n{'='*60}\n", "info")
            append_result(f"Running: {test_name}\n", "info")
            if com_port and baud_rate:
                append_result(f"Parameters: COM{com_port}, Baud Rate: {baud_rate}\n", "info")
            append_result(f"{'='*60}\n\n", "info")
            
            # Prepare command with parameters
            cmd = [sys.executable, script_path]
            if com_port is not None and baud_rate is not None:
                cmd.extend(['--port', str(com_port), '--baud', str(baud_rate)])
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.stdout:
                    append_result(result.stdout, "info")
                    
                    # Count individual test cases from output
                    test_count = result.stdout.count("Test ")  # Count "Test X:" lines
                    test_count = max(0, test_count)  # Ensure non-negative
                    
                if result.stderr:
                    append_result(f"\n⚠ Warnings:\n{result.stderr}\n", "warning")
                
                if result.returncode == 0:
                    append_result(f"\n✓ {test_name} - PASSED\n\n", "success")
                    # Return tuple: (success, test_count)
                    return (True, test_count if 'test_count' in locals() else 0)
                else:
                    append_result(f"\n✗ {test_name} - FAILED (Exit code: {result.returncode})\n\n", "error")
                    return (False, test_count if 'test_count' in locals() else 0)
                    
            except subprocess.TimeoutExpired:
                append_result(f"\n✗ {test_name} - TIMEOUT (Exceeded 60 seconds)\n\n", "error")
                return (False, 0)
            except Exception as e:
                append_result(f"\n✗ {test_name} - ERROR: {str(e)}\n\n", "error")
                return (False, 0)
        
        # Run selected test(s)
        append_result("Starting Test Execution...\n\n", "info")
        
        passed = 0
        total = 0
        test_details = []
        
        # Get parameters from input fields
        try:
            ac_port = int(self.test_ac_port_var.get())
            ac_baud = int(self.test_ac_baud_var.get())
            cc_port = int(self.test_cc_port_var.get())
            cc_baud = int(self.test_cc_baud_var.get())
        except ValueError:
            append_result("\n✗ Invalid parameters! Please enter valid COM port numbers and baud rates.\n", "error")
            return
        
        if test_type == 'air_conditioner' or test_type == 'all':
            total += 1
            result = run_single_test('test_air_conditioner.py', 'Air Conditioner API Tests', ac_port, ac_baud)
            # Handle tuple (success, test_count) or boolean
            if isinstance(result, tuple):
                success, test_count = result
            else:
                success = result
                test_count = 12  # Default 12 tests for Air Conditioner
            if success:
                passed += 1
            test_details.append(('Air Conditioner API Tests', success, test_count))
        
        if test_type == 'curtain_control' or test_type == 'all':
            total += 1
            result = run_single_test('test_curtain_control.py', 'Curtain Control API Tests', cc_port, cc_baud)
            # Handle tuple (success, test_count) or boolean
            if isinstance(result, tuple):
                success, test_count = result
            else:
                success = result
                test_count = 13  # Default 13 tests for Curtain Control
            if success:
                passed += 1
            test_details.append(('Curtain Control API Tests', success, test_count))
        
        # Calculate totals
        total_individual_tests = sum(count for _, _, count in test_details)
        passed_individual_tests = sum(count for name, success, count in test_details if success)
        
        # Summary
        append_result(f"\n{'='*60}\n", "info")
        append_result("Complete Test Results Summary\n", "info")
        append_result(f"{'='*60}\n", "info")
        append_result(f"Total Test Suites: {total}\n", "info")
        append_result(f"Passed Test Suites: {passed}\n", "success" if passed == total else "info")
        append_result(f"Failed Test Suites: {total - passed}\n", "error" if passed < total else "info")
        append_result(f"\nTotal Individual Tests Run: {total_individual_tests}\n", "info")
        append_result(f"Passed Individual Tests: {passed_individual_tests}\n", "success" if passed_individual_tests == total_individual_tests else "info")
        append_result(f"Failed Individual Tests: {total_individual_tests - passed_individual_tests}\n", "error" if passed_individual_tests < total_individual_tests else "info")
        
        append_result(f"\nDetailed Results by Board:\n", "info")
        for test_name, test_result, test_count in test_details:
            status = "✓ PASSED" if test_result else "✗ FAILED"
            append_result(f"  {test_name}: {status} ({test_count} individual tests executed)\n", "success" if test_result else "error")
        
        if passed == total and passed_individual_tests == total_individual_tests:
            append_result(f"\n✓ All {total_individual_tests} individual tests PASSED across {total} test suite(s)!\n", "success")
        elif passed == total:
            append_result(f"\n✓ All test suites PASSED! ({passed_individual_tests}/{total_individual_tests} individual tests passed)\n", "success")
        else:
            append_result(f"\n✗ {total - passed} test suite(s) FAILED\n", "error")
        
        # Buttons frame (placed in content_container so it's always visible)
        buttons_frame = tk.Frame(content_container, bg='#2b2b2b')
        buttons_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Go Back button (back to test menu) - make it more prominent
        go_back_btn = tk.Button(
            buttons_frame,
            text="← Go Back to Test Menu",
            command=self.show_test_menu,
            bg='#34495e',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=25,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2c3e50',
            activeforeground='#FFFFFF'
        )
        go_back_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Run again button
        run_again_btn = tk.Button(
            buttons_frame,
            text="Run Again",
            command=lambda: self.run_test_with_menu(test_type),
            bg='#3498db',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=25,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#2980b9',
            activeforeground='#FFFFFF'
        )
        run_again_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Return to main menu button
        return_btn = tk.Button(
            buttons_frame,
            text="Return to Main Menu",
            command=self.show_welcome_message,
            bg='#95a5a6',
            fg='#FFFFFF',
            font=('Arial', 11, 'bold'),
            padx=25,
            pady=10,
            relief=tk.RAISED,
            cursor='hand2',
            activebackground='#7f8c8d',
            activeforeground='#FFFFFF'
        )
        return_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
    
    def on_closing(self):
        """Handle application closing."""
        self.running = False
        
        if self.ac_connection and self.ac_connection.is_connected:
            self.ac_connection.close()
        
        if self.cc_connection and self.cc_connection.is_connected:
            self.cc_connection.close()
        
        self.root.destroy()


def main():
    """Main entry point."""
    root = tk.Tk()
    app = HomeAutomationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

