"""
System Monitoring - Real-time performance tracking and alerts.
"""

import psutil
import threading
import time
from datetime import datetime


class SystemMonitor:
    """
    Real-time system monitoring with alerts for resource issues.
    Toggle with 'monitor on/off' commands.
    """
    
    def __init__(self):
        """Initialize system monitor."""
        self.enabled = False
        self.monitor_thread = None
        self.alerts = []
        
        # Alert thresholds
        self.cpu_threshold = 80  # %
        self.mem_threshold = 85  # %
        self.disk_threshold = 90  # %
    
    def start_monitoring(self):
        """Start background monitoring thread."""
        if self.enabled and self.monitor_thread and self.monitor_thread.is_alive():
            return "System monitor already running, Sir."
        
        self.enabled = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        return "🖥️ System monitoring activated. I'll alert you if resources run low, Sir."
    
    def stop_monitoring(self):
        """Stop background monitoring."""
        self.enabled = False
        return "🖥️ System monitoring deactivated, Sir."
    
    def _monitor_loop(self):
        """Background monitoring loop (checks every 30 seconds)."""
        while self.enabled:
            self._check_resources()
            time.sleep(30)
    
    def _check_resources(self):
        """Check system resources and create alerts if needed."""
        # CPU check
        cpu = psutil.cpu_percent(interval=1)
        if cpu > self.cpu_threshold:
            alert = f"⚠️ High CPU usage: {cpu}%. Consider closing some processes, Sir."
            if alert not in self.alerts:
                self.alerts.append(alert)
                print(f"\n{alert}")
                print("You: ", end="", flush=True)
        
        # Memory check
        mem = psutil.virtual_memory()
        if mem.percent > self.mem_threshold:
            alert = f"⚠️ High memory usage: {mem.percent}%. {mem.available // (1024**3)}GB remaining."
            if alert not in self.alerts:
                self.alerts.append(alert)
                print(f"\n{alert}")
                print("You: ", end="", flush=True)
        
        # Disk check
        disk = psutil.disk_usage('/')
        if disk.percent > self.disk_threshold:
            alert = f"⚠️ Low disk space: {disk.percent}% used. {disk.free // (1024**3)}GB free."
            if alert not in self.alerts:
                self.alerts.append(alert)
                print(f"\n{alert}")
                print("You: ", end="", flush=True)
    
    def get_status(self):
        """
        Get current system status report.
        
        Returns:
            str: Detailed system stats
        """
        # CPU info
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # Memory info
        mem = psutil.virtual_memory()
        
        # Disk info
        disk = psutil.disk_usage('/')
        
        # Network info (basic)
        net = psutil.net_io_counters()
        
        # Process count
        process_count = len(psutil.pids())
        
        # Boot time
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        
        report = f"""🖥️ **System Status Report**
{'='*50}

**CPU:**
- Usage: {cpu_percent}% ({cpu_count} cores)
- Status: {'⚠️ HIGH' if cpu_percent > self.cpu_threshold else '✅ Normal'}

**Memory:**
- Usage: {mem.percent}% ({mem.used // (1024**3)}GB / {mem.total // (1024**3)}GB)
- Available: {mem.available // (1024**3)}GB
- Status: {'⚠️ HIGH' if mem.percent > self.mem_threshold else '✅ Normal'}

**Disk:**
- Usage: {disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)
- Free: {disk.free // (1024**3)}GB
- Status: {'⚠️ LOW SPACE' if disk.percent > self.disk_threshold else '✅ Normal'}

**Network:**
- Sent: {net.bytes_sent // (1024**2)}MB
- Received: {net.bytes_recv // (1024**2)}MB

**System:**
- Processes: {process_count}
- Uptime: {uptime.days}d {uptime.seconds // 3600}h {(uptime.seconds % 3600) // 60}m
- Boot Time: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}

{'='*50}
Monitoring: {'🟢 Active' if self.enabled else '🔴 Inactive'}"""
        
        return report
    
    def get_recent_alerts(self):
        """
        Get recent alerts.
        
        Returns:
            str: Recent alerts list
        """
        if not self.alerts:
            return "✅ No recent alerts, Sir. All systems nominal."
        
        recent = self.alerts[-5:]
        result = "⚠️ **Recent Alerts:**\n"
        for alert in recent:
            result += f"{alert}\n"
        
        return result
    
    def clear_alerts(self):
        """Clear all alerts."""
        count = len(self.alerts)
        self.alerts = []
        return f"🧹 Cleared {count} alert(s), Sir."
