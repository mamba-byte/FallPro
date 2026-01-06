"""
Home Automation System API

This package provides classes for communicating with PIC16F877A microcontrollers
via UART for home automation applications.
"""

from .base_connection import HomeAutomationSystemConnection
from .air_conditioner_connection import AirConditionerSystemConnection
from .curtain_control_connection import CurtainControlSystemConnection

__all__ = [
    'HomeAutomationSystemConnection',
    'AirConditionerSystemConnection',
    'CurtainControlSystemConnection'
]

