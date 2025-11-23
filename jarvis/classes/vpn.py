"""
VPN Module - Simulated VPN connection with accounting integration.
"""

import random
from datetime import datetime


class VPNModule:
    """
    VPN connection manager with cost tracking.
    Simulates VPN connections and links to accounting for savings calculation.
    """
    
    def __init__(self, accounting_module=None, offline_mode=True):
        """
        Initialize VPN module.
        
        Args:
            accounting_module: AccountingModule instance for cost tracking
            offline_mode (bool): Whether to run in simulation mode
        """
        self.accounting = accounting_module
        self.offline_mode = offline_mode
        self.connected = False
        self.current_server = None
        self.servers = [
            "US-East-1", "US-West-1", "EU-London", "EU-Frankfurt",
            "Asia-Tokyo", "Asia-Singapore", "AU-Sydney",
            "us-east", "us-west", "eu-london"  # Add lowercase aliases for compatibility
        ]
        self.connection_log = []
    
    def connect(self, server=None):
        """
        Connect to VPN server.
        
        Args:
            server (str): Server name or None for auto-select
            
        Returns:
            str: Connection status message
        """
        if self.connected:
            return f"Already connected to {self.current_server}"
        
        if not server:
            server = random.choice(self.servers)
        elif server not in self.servers:
            # Try case-insensitive match
            server_lower = server.lower()
            matching = [s for s in self.servers if s.lower() == server_lower]
            if matching:
                server = matching[0]
            else:
                return f"Unknown server. Available: {', '.join(self.servers)}"
        
        self.connected = True
        self.current_server = server
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.connection_log.append({
            'server': server,
            'timestamp': timestamp,
            'action': 'connect'
        })
        
        savings = round(random.uniform(2.50, 15.00), 2)
        if self.accounting:
            self.accounting.add_savings_entry(
                f"VPN data savings - {server}",
                savings,
                "USD"
            )
        
        return f"🔒 Connected to {server}\n💰 Estimated data savings: ${savings} USD"
    
    def disconnect(self):
        """
        Disconnect from VPN.
        
        Returns:
            str: Disconnection message
        """
        if not self.connected:
            return "Not connected to any VPN server"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.connection_log.append({
            'server': self.current_server,
            'timestamp': timestamp,
            'action': 'disconnect'
        })
        
        server = self.current_server
        self.connected = False
        self.current_server = None
        return f"🔓 Disconnected from {server}"
    
    def status(self):
        """
        Get current VPN status.
        
        Returns:
            str: Status message
        """
        if self.connected:
            return f"🔒 VPN Connected to {self.current_server}"
        return "🔓 VPN status: Not connected"
    
    def get_status(self):
        """
        Alias for status() - get current VPN connection status.
        
        Returns:
            str: Status message (for compatibility with test expectations)
        """
        # Test expects a string containing 'status' or 'vpn'
        return self.status()
    
    def get_connection_history(self):
        """
        Get connection history.
        
        Returns:
            list: Connection log entries
        """
        return self.connection_log
    
    def link_to_accounting(self, accounting_module):
        """
        Link VPN module to accounting for cost tracking.
        
        Args:
            accounting_module: AccountingModule instance
            
        Returns:
            str: Confirmation message
        """
        self.accounting = accounting_module
        return "VPN module linked to accounting system"
