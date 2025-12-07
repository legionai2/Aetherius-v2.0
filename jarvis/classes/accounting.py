"""
Invoice generation and currency conversion module.

Uses free exchange rate APIs with caching and fallback mechanisms.
Supports offline mode with hardcoded fallback rates.
"""

import requests
from datetime import datetime, timedelta


class AccountingModule:
    """
    Invoice generation and currency conversion module.
    
    Uses free exchange rate APIs with caching and fallback mechanisms.
    Supports offline mode with hardcoded fallback rates.
    """
    
    def __init__(self, offline_mode=False):
        """Initialize with fallback rates and cache."""
        self.offline_mode = offline_mode
        # Offline fallback rates (updated 2025-11-17)
        self.currencies = {
            'USD': 1.0,
            'EUR': 0.92,
            'GBP': 0.79,
            'JPY': 149.50,
            'CAD': 1.39,
            'AUD': 1.53,
            'CHF': 0.88,
            'CNY': 7.24
        }
        self.last_update = None
        self.cache_duration_hours = 1  # Update rates hourly
    
    def update_rates(self):
        """
        Update exchange rates from free APIs with fallback.
        
        Uses Frankfurter API (primary, no key required) and
        exchangerate-api.com (fallback) with proper error handling.
        
        Returns:
            bool: True if rates updated successfully, False otherwise
        """
        if self.offline_mode:
            return False
        
        # Check cache freshness
        if self.last_update:
            cache_age = datetime.now() - self.last_update
            if cache_age < timedelta(hours=self.cache_duration_hours):
                return True  # Rates are fresh
        
        # Primary API: Frankfurter (no key, unlimited)
        apis = [
            "https://api.frankfurter.dev/v1/latest?base=USD",
            "https://open.exchangerate-api.com/v6/latest/USD"
        ]
        
        for api_url in apis:
            try:
                response = requests.get(api_url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Frankfurter format
                    if 'rates' in data:
                        self.currencies.update(data['rates'])
                        self.currencies['USD'] = 1.0  # Base currency
                    # ExchangeRate-API format
                    elif 'conversion_rates' in data:
                        self.currencies.update(data['conversion_rates'])
                    
                    self.last_update = datetime.now()
                    return True
                    
            except requests.exceptions.RequestException:
                continue  # Try next API
        
        return False  # All APIs failed, using cached/fallback rates
    
    def convert_currency(self, amount, from_currency='USD', to_currency='USD'):
        """
        Convert amount between currencies.
        
        Args:
            amount (float): Amount to convert
            from_currency (str): Source currency code (e.g., 'USD')
            to_currency (str): Target currency code (e.g., 'EUR')
            
        Returns:
            float: Converted amount
        """
        # Update rates if needed
        self.update_rates()
        
        # Get exchange rates (default to 1.0 if not found)
        from_rate = self.currencies.get(from_currency.upper(), 1.0)
        to_rate = self.currencies.get(to_currency.upper(), 1.0)
        
        # Convert: amount → USD → target currency
        amount_in_usd = amount / from_rate
        converted = amount_in_usd * to_rate
        
        return round(converted, 2)
    
    def generate_invoice(self, amount, currency='USD', description="JARVIS Service", to_email=None, secure_channel=None):
        """
        Generate invoice with optional email notification.
        
        Args:
            amount (float): Invoice amount
            currency (str): Currency code (default: USD)
            description (str): Invoice description
            to_email (str): Optional email to send invoice
            secure_channel: SecureChannel instance for email notifications
            
        Returns:
            str: Formatted invoice text
        """
        # Convert to USD for reference
        amount_usd = self.convert_currency(amount, currency, 'USD')
        
        # Generate invoice
        invoice_date = datetime.now().strftime('%Y-%m-%d')
        
        invoice = f"""
📄 JARVIS INVOICE
════════════════════════════════════════
Date: {invoice_date}
Description: {description}

Amount: {amount} {currency}
USD Equivalent: ${amount_usd:.2f} USD

Payment Due: Net 30
════════════════════════════════════════
        """.strip()
        
        # Send email if requested
        if to_email and not self.offline_mode and secure_channel:
            try:
                secure_channel.send_email_notification("JARVIS Invoice", invoice)
            except Exception as e:
                import logging
                logging.getLogger(__name__).debug(f"Email notification failed (non-critical): {e}")
        
        return invoice
    
    def list_currencies(self):
        """
        List supported currencies with current rates.
        
        Returns:
            str: Formatted currency list
        """
        self.update_rates()
        
        result = "💱 Supported Currencies (vs USD):\n"
        result += "=" * 40 + "\n"
        
        for code, rate in sorted(self.currencies.items()):
            if code != 'USD':
                result += f"{code}: {rate:.4f}\n"
        
        if self.last_update:
            update_time = self.last_update.strftime('%Y-%m-%d %H:%M:%S')
            result += f"\nLast updated: {update_time}"
        else:
            result += "\nUsing fallback rates (offline mode)"
        
        return result
    
    def add_savings_entry(self, description, amount, currency='USD'):
        """
        Add a savings entry (e.g., from VPN data savings).
        
        Args:
            description (str): Description of savings
            amount (float): Savings amount
            currency (str): Currency code
            
        Returns:
            str: Confirmation message
        """
        # This is a placeholder method for tracking savings
        # In a real implementation, this would save to a database or file
        return f"✅ Logged savings: {description} - {amount} {currency}"
