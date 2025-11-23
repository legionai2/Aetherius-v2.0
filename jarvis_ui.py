#!/usr/bin/env python3
"""
JARVIS Multi-Tasking UI Launcher

Standalone launcher for the Marvel-style holographic display.
Run this in a separate terminal tab/window while JARVIS chat is running.

Usage:
    python jarvis_ui.py
"""

import sys
sys.path.insert(0, '.')

from jarvis.classes.multitask_ui import JARVISMultiTaskUI
from jarvis.classes.tasks import TaskManager
from jarvis.classes.habits import HabitTracker
from jarvis.classes.weather import WeatherModule
from jarvis.classes.monitoring import SystemMonitor
from jarvis.utils import get_key
from cryptography.fernet import Fernet

# Initialize cipher and modules
cipher = Fernet(get_key())
tasks = TaskManager(cipher)
habits = HabitTracker(cipher)
weather = WeatherModule(offline_mode=False)  # Enable live weather data
monitor = SystemMonitor()

# Launch the UI
if __name__ == "__main__":
    print("🚀 Launching JARVIS Multi-Tasking Interface...")
    print("Press 'q' to quit\n")
    
    app = JARVISMultiTaskUI(tasks, habits, weather, monitor)
    app.run()
