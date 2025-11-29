"""
Rich Terminal Dashboard - Live status display with Marvel-style aesthetics.
"""

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.text import Text
from datetime import datetime
import psutil
import threading
import time


class Dashboard:
    """
    Rich terminal UI dashboard showing real-time system status.
    Toggle with 'dashboard on/off' commands.
    Enhanced with modular widgets, theme switching, and notifications.
    """
    
    def __init__(self, tasks, habits, timer, weather):
        """
        Initialize dashboard with module references.
        
        Args:
            tasks: TaskManager instance
            habits: HabitTracker instance
            timer: TimerModule instance
            weather: WeatherModule instance
        """
        self.console = Console()
        self.tasks = tasks
        self.habits = habits
        self.timer = timer
        self.weather = weather
        self.enabled = False
        self.live = None
        self.dashboard_thread = None
        self.theme = "dark"  # dark, light, or amber
        self.notifications = []
        self.widgets = {
            'tasks': True,
            'habits': True,
            'system': True,
            'weather': True,
            'notifications': True
        }
    
    def start(self):
        """Start live dashboard in background thread."""
        if self.enabled:
            return "Dashboard already running, Sir."
        
        self.enabled = True
        self.dashboard_thread = threading.Thread(target=self._run_dashboard, daemon=True)
        self.dashboard_thread.start()
        return "📊 Dashboard activated. Press Ctrl+C to return to command mode."
    
    def stop(self):
        """Stop live dashboard and clean up resources."""
        self.enabled = False
        if self.live:
            try:
                self.live.stop()
            except Exception:
                pass  # Ignore if already stopped
        if self.dashboard_thread and self.dashboard_thread.is_alive():
            self.dashboard_thread.join(timeout=2)
        self.live = None
        return "📊 Dashboard deactivated, Sir."
    
    def _run_dashboard(self):
        """Run live updating dashboard."""
        layout = self._create_layout()
        
        with Live(layout, console=self.console, refresh_per_second=1, screen=True) as live:
            self.live = live
            while self.enabled:
                layout = self._create_layout()
                live.update(layout)
                time.sleep(1)
    
    def _create_layout(self):
        """Create dashboard layout with all panels."""
        layout = Layout()
        
        # Split into header and body
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3)
        )
        
        # Split body into left and right
        layout["body"].split_row(
            Layout(name="left"),
            Layout(name="right")
        )
        
        # Populate panels
        layout["header"].update(self._create_header())
        layout["left"].update(self._create_tasks_panel())
        layout["right"].update(self._create_system_panel())
        layout["footer"].update(self._create_footer())
        
        return layout
    
    def _create_header(self):
        """Create header panel with JARVIS branding."""
        title = Text("JARVIS - Personal AI Assistant", style="bold cyan")
        subtitle = Text(f"Online • {datetime.now().strftime('%A, %B %d, %Y %I:%M:%S %p')}", style="dim")
        content = Text.assemble(title, "\n", subtitle)
        return Panel(content, style="cyan", border_style="bright_cyan")
    
    def _create_tasks_panel(self):
        """Create tasks and habits panel."""
        # Tasks table
        tasks_table = Table(title="📋 Active Tasks", show_header=True, header_style="bold magenta")
        tasks_table.add_column("ID", style="dim", width=4)
        tasks_table.add_column("Task", style="white")
        tasks_table.add_column("Priority", width=8)
        
        active_tasks = [t for t in self.tasks.tasks if not t['completed']][:5]
        for task in active_tasks:
            priority_emoji = "🔴" if task['priority'] == "high" else "🟡" if task['priority'] == "medium" else "🟢"
            tasks_table.add_row(
                str(task['id']),
                task['description'][:40],
                f"{priority_emoji} {task['priority']}"
            )
        
        if not active_tasks:
            tasks_table.add_row("", "No pending tasks", "")
        
        # Habits table
        habits_table = Table(title="🎯 Habit Streaks", show_header=True, header_style="bold green")
        habits_table.add_column("Habit", style="white")
        habits_table.add_column("Streak", width=8)
        
        for habit in self.habits.habits[:3]:
            streak = habit.get('streak', 0)
            streak_text = f"🔥 {streak} days" if streak > 0 else "❌ 0"
            habits_table.add_row(habit['name'], streak_text)
        
        if not self.habits.habits:
            habits_table.add_row("No habits tracked", "")
        
        # Combine tables into a group
        from rich.console import Group
        combined = Group(tasks_table, habits_table)
        return Panel(combined, title="Productivity", border_style="magenta")
    
    def _create_system_panel(self):
        """Create system stats panel."""
        # System stats
        cpu_percent = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        stats_table = Table(show_header=False, box=None)
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="white")
        
        stats_table.add_row("CPU Usage", f"{cpu_percent}%")
        stats_table.add_row("Memory", f"{mem.percent}% ({mem.used // (1024**3)}GB / {mem.total // (1024**3)}GB)")
        stats_table.add_row("Disk", f"{disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)")
        
        # Timer status
        timer_text = self.timer.timer_status()
        timer_status = timer_text.split('\n')[0] if timer_text else "No active timer"
        
        # Build system panel content
        from rich.console import Group
        system_content = Group(
            Text("🖥️ System Status", style="bold cyan"),
            stats_table,
            Text("\n⏱️ Timer", style="bold yellow"),
            Text(timer_status)
        )
        return Panel(system_content, title="System", border_style="cyan")
    
    def _create_footer(self):
        """Create footer with controls."""
        footer_text = Text.assemble(
            ("Commands: ", "dim"),
            ("'dashboard off' to exit", "bold green"),
            (" | ", "dim"),
            ("Type commands normally", "white")
        )
        return Panel(footer_text, style="dim")
    
    def theme_switch(self, theme_name):
        """
        Switch dashboard theme.
        
        Args:
            theme_name (str): Theme name (dark, light, amber)
            
        Returns:
            str: Confirmation message
        """
        valid_themes = ['dark', 'light', 'amber']
        if theme_name.lower() not in valid_themes:
            return f"Invalid theme. Available: {', '.join(valid_themes)}"
        
        self.theme = theme_name.lower()
        return f"Dashboard theme switched to {self.theme}"
    
    def add_notification(self, message, priority="info"):
        """
        Add notification to dashboard.
        
        Args:
            message (str): Notification message
            priority (str): Priority level (info, warning, error)
            
        Returns:
            str: Confirmation message
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.notifications.append({
            'message': message,
            'priority': priority,
            'timestamp': timestamp
        })
        
        # Keep only last 10 notifications
        if len(self.notifications) > 10:
            self.notifications = self.notifications[-10:]
        
        return "Notification added to dashboard"
    
    def toggle_widget(self, widget_name):
        """
        Toggle visibility of dashboard widgets.
        
        Args:
            widget_name (str): Widget name (tasks, habits, system, weather, notifications)
            
        Returns:
            str: Confirmation message
        """
        if widget_name not in self.widgets:
            return f"Unknown widget. Available: {', '.join(self.widgets.keys())}"
        
        self.widgets[widget_name] = not self.widgets[widget_name]
        status = "enabled" if self.widgets[widget_name] else "disabled"
        return f"Widget '{widget_name}' {status}"
    
    def get_theme_colors(self):
        """Get color scheme based on current theme."""
        themes = {
            'dark': {
                'primary': 'cyan',
                'secondary': 'magenta',
                'accent': 'bright_cyan',
                'text': 'white'
            },
            'light': {
                'primary': 'blue',
                'secondary': 'purple',
                'accent': 'bright_blue',
                'text': 'black'
            },
            'amber': {
                'primary': 'yellow',
                'secondary': 'bright_yellow',
                'accent': 'gold1',
                'text': 'white'
            }
        }
        return themes.get(self.theme, themes['dark'])
    
    # === FINE-TUNING UI HOOKS ===
    
    def finetune_form(self, model: str = "llama2", samples: list = None) -> str:
        """
        Simple UI hook for Ollama fine-tuning (zero-trust).
        
        Args:
            model: Base model name
            samples: Training samples (list of prompt/response dicts)
            
        Returns:
            str: Fine-tune job status
        """
        samples = samples or []
        try:
            from .learning import FederatedLearning
            fl = FederatedLearning()
            result = fl.ollama_finetune(model, samples, zero_trust=True)
            self._log_finetune_metrics(model, len(samples), result)
            return f"🔧 Fine-tune: {result['message']}"
        except Exception as e:
            return f"⚠️ Fine-tune error: {str(e)}"
    
    def _log_finetune_metrics(self, model: str, sample_count: int, result: dict):
        """Log fine-tuning metrics for tracking."""
        import logging
        logger = logging.getLogger("finetune")
        logger.info(f"Model: {model}, Samples: {sample_count}, Status: {result.get('status')}")
    
    def get_finetune_panel(self) -> str:
        """Get fine-tuning status panel for dashboard display."""
        try:
            from .learning import FederatedLearning
            fl = FederatedLearning()
            status = fl.get_finetune_status()
            return f"🔧 Jobs: {status['active_jobs']} | Budget: {status['privacy_budget_remaining']:.1f}"
        except Exception:
            return "🔧 Fine-tune: Offline"

    def knowledge_block(self, query: str) -> str:
        """
        Search knowledge blocks with semantic matching.
        Integrates RAG and tactical guidance.

        Args:
            query: Search query

        Returns:
            str: Formatted search results
        """
        try:
            from .knowledge import KnowledgeManager
            km = KnowledgeManager()
            results = km.knowledge_block(query, limit=5)
            if not results:
                return f"📚 No knowledge blocks found for '{query}'"
            output = f"📚 Knowledge results for '{query}':\n"
            for r in results:
                output += f"  [{r['block_id'][:8]}] {r['title']}: {r['preview'][:60]}...\n"
            return output
        except Exception as e:
            return f"⚠️ Knowledge search error: {str(e)}"
