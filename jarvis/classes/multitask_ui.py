"""
Multi-Tasking UI - Marvel-style holographic displays with split-pane dashboard.
Uses Textual framework for advanced terminal UI with parallel processing views.
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Static, DataTable, Label, RichLog
from textual.reactive import reactive
from textual import work
from datetime import datetime
import psutil
import asyncio


class SystemStatsWidget(Static):
    """Real-time system statistics widget."""
    
    cpu_percent = reactive(0.0)
    mem_percent = reactive(0.0)
    disk_percent = reactive(0.0)
    
    def compose(self) -> ComposeResult:
        yield Label("🖥️ System Resources", id="system-header")
        yield Static(id="system-content")
    
    def on_mount(self) -> None:
        """Start periodic updates when mounted."""
        self.update_stats()
        self.set_interval(2, self.update_stats)
    
    def update_stats(self) -> None:
        """Update system statistics."""
        self.cpu_percent = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        self.mem_percent = mem.percent
        disk = psutil.disk_usage('/')
        self.disk_percent = disk.percent
        
        # Update display
        content = f"""
CPU:  {'█' * int(self.cpu_percent / 5):<20} {self.cpu_percent:5.1f}%
MEM:  {'█' * int(self.mem_percent / 5):<20} {self.mem_percent:5.1f}%
DISK: {'█' * int(self.disk_percent / 5):<20} {self.disk_percent:5.1f}%
"""
        self.query_one("#system-content", Static).update(content)


class TasksWidget(Static):
    """Active tasks widget."""
    
    def __init__(self, tasks_manager):
        super().__init__()
        self.tasks = tasks_manager
    
    def compose(self) -> ComposeResult:
        yield Label("📋 Active Tasks", id="tasks-header")
        yield Static(id="tasks-content")
    
    def on_mount(self) -> None:
        """Start periodic updates."""
        self.update_tasks()
        self.set_interval(5, self.update_tasks)
    
    def update_tasks(self) -> None:
        """Update tasks display."""
        active = [t for t in self.tasks.tasks if not t['completed']][:5]
        
        if not active:
            content = "\n[dim]No pending tasks[/dim]"
        else:
            lines = []
            for t in active:
                emoji = "🔴" if t['priority'] == "high" else "🟡" if t['priority'] == "medium" else "🟢"
                desc = t['description'][:35] + "..." if len(t['description']) > 35 else t['description']
                lines.append(f"{emoji} [{t['id']}] {desc}")
            content = "\n" + "\n".join(lines)
        
        self.query_one("#tasks-content", Static).update(content)


class HabitsWidget(Static):
    """Habit streaks widget."""
    
    def __init__(self, habits_tracker):
        super().__init__()
        self.habits = habits_tracker
    
    def compose(self) -> ComposeResult:
        yield Label("🎯 Habit Streaks", id="habits-header")
        yield Static(id="habits-content")
    
    def on_mount(self) -> None:
        """Start periodic updates."""
        self.update_habits()
        self.set_interval(5, self.update_habits)
    
    def update_habits(self) -> None:
        """Update habits display."""
        if not self.habits.habits:
            content = "\n[dim]No habits tracked[/dim]"
        else:
            lines = []
            for h in self.habits.habits[:4]:
                streak = h.get('streak', 0)
                emoji = "🔥" if streak > 0 else "❌"
                name = h['name'][:25] + "..." if len(h['name']) > 25 else h['name']
                lines.append(f"{emoji} {name}: {streak} days")
            content = "\n" + "\n".join(lines)
        
        self.query_one("#habits-content", Static).update(content)


class WeatherWidget(Static):
    """Weather information widget."""
    
    def __init__(self, weather_module):
        super().__init__()
        self.weather = weather_module
    
    def compose(self) -> ComposeResult:
        yield Label("🌤️ Weather", id="weather-header")
        yield Static(id="weather-content")
    
    def on_mount(self) -> None:
        """Initial weather update."""
        self.update_weather()
        self.set_interval(300, self.update_weather)  # Every 5 minutes
    
    def update_weather(self) -> None:
        """Update weather display."""
        # Get current weather (simplified)
        result = self.weather.get_weather()
        
        # Extract key info
        if "Offline" in result or "Error" in result:
            content = "\n[dim]Weather unavailable[/dim]"
        else:
            # Parse the weather info (simplified)
            lines = result.split('\n')[:3]
            content = "\n" + "\n".join(lines)
        
        self.query_one("#weather-content", Static).update(content)


class NotificationPanel(RichLog):
    """Scrollable notification panel for alerts and messages."""
    
    def on_mount(self) -> None:
        """Initialize notification panel."""
        self.write("═" * 50)
        self.write("🔔 JARVIS Notification Center")
        self.write("═" * 50)
        self.write(f"[dim]{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - System initialized[/dim]")
    
    def add_notification(self, message: str, level: str = "info") -> None:
        """Add a notification to the panel."""
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        if level == "error":
            self.write(f"[red]❌ {timestamp}[/red] {message}")
        elif level == "warning":
            self.write(f"[yellow]⚠️  {timestamp}[/yellow] {message}")
        elif level == "success":
            self.write(f"[green]✅ {timestamp}[/green] {message}")
        else:
            self.write(f"[cyan]ℹ️  {timestamp}[/cyan] {message}")


class JARVISMultiTaskUI(App):
    """
    Marvel-style JARVIS Multi-Tasking UI.
    
    Split-pane dashboard with real-time widgets and notification panel.
    """
    
    CSS = """
    Screen {
        layout: grid;
        grid-size: 2 3;
        grid-rows: 1fr 1fr 2fr;
    }
    
    #left-panel {
        column-span: 1;
        row-span: 2;
        border: solid green;
        padding: 1;
    }
    
    #right-top {
        column-span: 1;
        row-span: 1;
        border: solid cyan;
        padding: 1;
    }
    
    #right-middle {
        column-span: 1;
        row-span: 1;
        border: solid magenta;
        padding: 1;
    }
    
    #notifications {
        column-span: 2;
        row-span: 1;
        border: solid yellow;
        padding: 1;
    }
    
    Label {
        text-style: bold;
        color: cyan;
        margin-bottom: 1;
    }
    
    #system-header {
        color: green;
    }
    
    #tasks-header {
        color: magenta;
    }
    
    #habits-header {
        color: cyan;
    }
    
    #weather-header {
        color: yellow;
    }
    """
    
    TITLE = "JARVIS - Multi-Tasking Interface"
    SUB_TITLE = "Marvel-Style Holographic Display"
    
    def __init__(self, tasks, habits, weather, monitor):
        """
        Initialize JARVIS multi-tasking UI.
        
        Args:
            tasks: TaskManager instance
            habits: HabitTracker instance
            weather: WeatherModule instance
            monitor: SystemMonitor instance
        """
        super().__init__()
        self.tasks_manager = tasks
        self.habits_tracker = habits
        self.weather_module = weather
        self.system_monitor = monitor
    
    def compose(self) -> ComposeResult:
        """Create the UI layout."""
        yield Header()
        
        # Left panel: System stats + Weather
        with Vertical(id="left-panel"):
            yield SystemStatsWidget()
            yield WeatherWidget(self.weather_module)
        
        # Right top: Tasks
        with Container(id="right-top"):
            yield TasksWidget(self.tasks_manager)
        
        # Right middle: Habits
        with Container(id="right-middle"):
            yield HabitsWidget(self.habits_tracker)
        
        # Bottom: Notifications
        with Container(id="notifications"):
            yield NotificationPanel()
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Called when app is mounted."""
        # Add startup notification
        notif_panel = self.query_one(NotificationPanel)
        notif_panel.add_notification("Multi-tasking interface online, Sir.", "success")
        notif_panel.add_notification("All systems nominal.", "info")
    
    def add_notification(self, message: str, level: str = "info") -> None:
        """
        Add notification to the panel.
        
        Args:
            message: Notification message
            level: 'info', 'success', 'warning', or 'error'
        """
        try:
            notif_panel = self.query_one(NotificationPanel)
            notif_panel.add_notification(message, level)
        except Exception:
            pass  # UI might not be ready yet


class MultiTaskUIController:
    """Controller to manage the multi-tasking UI lifecycle."""
    
    def __init__(self, tasks, habits, weather, monitor):
        """
        Initialize controller.
        
        Args:
            tasks: TaskManager instance
            habits: HabitTracker instance
            weather: WeatherModule instance
            monitor: SystemMonitor instance
        """
        self.tasks = tasks
        self.habits = habits
        self.weather = weather
        self.monitor = monitor
        self.app = None
        self.is_running = False
        self.ui_thread = None
    
    def _run_app_thread(self):
        """Run the Textual app in background thread."""
        try:
            self.app = JARVISMultiTaskUI(self.tasks, self.habits, self.weather, self.monitor)
            self.app.run()
        except Exception as e:
            print(f"\n❌ UI Error: {str(e)}\n", flush=True)
        finally:
            self.is_running = False
            self.app = None
    
    def start(self):
        """Provide instructions to launch the multi-tasking UI."""
        return """📊 Multi-Tasking UI Instructions, Sir:

Due to terminal limitations, the holographic display must run separately.

🚀 **Option 1: Separate Terminal (Recommended)**
   Open a new Shell tab and run:
   
   python jarvis_ui.py

🚀 **Option 2: Tmux/Screen**
   In a tmux pane or screen window:
   
   python jarvis_ui.py

💡 The split-pane dashboard shows:
   - 🖥️  System Resources (CPU/RAM/Disk)
   - 📋 Active Tasks  
   - 🎯 Habit Streaks
   - 🌤️  Weather Info
   - 🔔 Notification Panel

Press 'q' in the UI window to exit."""
    
    def stop(self):
        """Stop the multi-tasking UI."""
        if self.app and self.is_running:
            try:
                self.app.exit()
            except Exception:
                pass
            
            # Wait for thread to finish (with timeout)
            if self.ui_thread and self.ui_thread.is_alive():
                self.ui_thread.join(timeout=2)
            
            self.is_running = False
            self.app = None
            return "📊 Multi-tasking UI closed, Sir."
        
        return "ℹ️ Multi-tasking UI not running, Sir."
    
    def get_status(self):
        """Get UI status."""
        return """📊 Multi-Tasking UI Status:

The holographic display runs independently in a separate terminal.

To launch: python jarvis_ui.py

Features:
  - 🖥️  System Resources (CPU/RAM/Disk) - updates every 2s
  - 📋 Active Tasks - updates every 5s
  - 🎯 Habit Streaks - updates every 5s
  - 🌤️  Weather Info - updates every 5min
  - 🔔 Notification Panel - scrollable log

Use 'ui start' for launch instructions."""
