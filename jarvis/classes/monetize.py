"""
Monetization Module - Usage limits and premium features.
Extended with A/B testing and monetization dashboard.
"""

import json
import random
from datetime import datetime, timedelta


USAGE_FILE = "usage_limits.json"


class MonetizationModule:
    """
    Manage usage limits and premium feature access.
    """
    
    def __init__(self, usage_file=USAGE_FILE):
        """Initialize monetization module."""
        self.usage_file = usage_file
        self.usage_data = self._load_usage()
        self.usage = self.usage_data  # Alias for backward compatibility
        self.limits = {
            'free': {
                'api_calls_per_day': 50,
                'storage_mb': 100,
                'features': ['basic']
            },
            'premium': {
                'api_calls_per_day': 500,
                'storage_mb': 1000,
                'features': ['basic', 'advanced', 'priority_support']
            }
        }
    
    def _load_usage(self):
        """Load usage data from file."""
        try:
            with open(self.usage_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'tier': 'free',
                'api_calls_today': 0,
                'last_reset': datetime.now().isoformat(),
                'total_api_calls': 0
            }
    
    def check_usage_limit(self):
        """
        Check if user has hit usage limit.
        
        Returns:
            dict or str: Usage limit status dict or upgrade message string
        """
        # Reset daily counter if needed
        last_reset = datetime.fromisoformat(self.usage_data['last_reset'])
        if datetime.now() - last_reset > timedelta(days=1):
            self.usage_data['api_calls_today'] = 0
            self.usage_data['last_reset'] = datetime.now().isoformat()
            self._save_usage()
        
        tier = self.usage_data['tier']
        limit = self.limits[tier]['api_calls_per_day']
        
        # Support both 'api_calls_today' and 'api_calls' for compatibility
        calls = self.usage_data.get('api_calls_today', self.usage_data.get('api_calls', 0))
        
        # If limit exceeded, return upgrade prompt string
        if calls >= limit:
            return f"⚠️ Daily API limit reached ({limit} calls). Upgrade to Premium for 10x more!"
        
        return {
            'limit_reached': calls >= limit,
            'calls_used': calls,
            'calls_limit': limit,
            'remaining': max(0, limit - calls),
            'tier': tier
        }
    
    def track_api_call(self):
        """
        Track an API call and check limits.
        
        Returns:
            tuple: (allowed: bool, message: str)
        """
        status = self.check_usage_limit()
        
        # Handle string response (limit exceeded)
        if isinstance(status, str):
            return False, status
        
        # Handle dict response (within limits)
        if status['limit_reached']:
            return False, f"Daily API limit reached ({status['calls_limit']} calls). Upgrade to Premium for more!"
        
        self.usage_data['api_calls_today'] += 1
        self.usage_data['total_api_calls'] += 1
        self._save_usage()
        
        remaining = status['calls_limit'] - self.usage_data['api_calls_today']
        return True, f"API call tracked. {remaining} remaining today."
    
    def _save_usage(self):
        """Save usage data to file."""
        with open(self.usage_file, 'w') as f:
            json.dump(self.usage_data, f, indent=2)
    
    def upgrade_to_premium(self):
        """
        Upgrade to premium tier.
        
        Returns:
            str: Confirmation message
        """
        self.usage_data['tier'] = 'premium'
        self._save_usage()
        return "🎉 Upgraded to Premium! Enjoy unlimited features."
    
    def get_usage_stats(self):
        """
        Get current usage statistics.
        
        Returns:
            str: Usage summary
        """
        tier = self.usage_data['tier']
        calls_today = self.usage_data['api_calls_today']
        limit = self.limits[tier]['api_calls_per_day']
        
        stats = f"📊 Usage Stats ({tier.upper()} tier):\n"
        stats += f"API Calls Today: {calls_today}/{limit}\n"
        stats += f"Total API Calls: {self.usage_data['total_api_calls']}\n"
        return stats
    
    # === A/B TESTING FEATURES ===
    
    def assign_variant(self, test_id: str) -> str:
        """
        Assign user to A/B test variant.
        
        Args:
            test_id: Unique test identifier
            
        Returns:
            str: Variant assigned ('A' or 'B')
        """
        if 'ab_tests' not in self.usage_data:
            self.usage_data['ab_tests'] = {}
        
        if test_id in self.usage_data['ab_tests']:
            return self.usage_data['ab_tests'][test_id]['variant']
        
        variant = random.choice(['A', 'B'])
        self.usage_data['ab_tests'][test_id] = {
            'variant': variant,
            'metrics': {},
            'assigned_at': datetime.now().isoformat()
        }
        self._save_usage()
        return variant
    
    def log_metric(self, test_id: str, metric_name: str, value: float) -> str:
        """
        Log metric for A/B test.
        
        Args:
            test_id: Test identifier
            metric_name: Metric to track (e.g., 'conversion', 'clicks')
            value: Metric value
            
        Returns:
            str: Confirmation message
        """
        if 'ab_tests' not in self.usage_data:
            return "No active tests"
        
        if test_id not in self.usage_data['ab_tests']:
            return f"Test {test_id} not found. Assign variant first."
        
        if 'metrics' not in self.usage_data['ab_tests'][test_id]:
            self.usage_data['ab_tests'][test_id]['metrics'] = {}
        
        self.usage_data['ab_tests'][test_id]['metrics'][metric_name] = value
        self._save_usage()
        return f"✅ Logged {metric_name}={value} for test {test_id}"
    
    def analyze_test(self, test_id: str) -> str:
        """
        Analyze A/B test results.
        
        Args:
            test_id: Test identifier
            
        Returns:
            str: Test analysis summary
        """
        if 'ab_tests' not in self.usage_data or test_id not in self.usage_data['ab_tests']:
            return f"❌ Test '{test_id}' not found"
        
        test = self.usage_data['ab_tests'][test_id]
        variant = test['variant']
        metrics = test.get('metrics', {})
        
        analysis = f"📊 A/B Test Analysis: {test_id}\n"
        analysis += f"Variant: {variant}\n"
        analysis += f"Metrics:\n"
        
        if metrics:
            for metric, value in metrics.items():
                analysis += f"  • {metric}: {value}\n"
        else:
            analysis += "  No metrics logged yet\n"
        
        return analysis
    
    def list_tests(self) -> str:
        """
        List all active A/B tests.
        
        Returns:
            str: List of tests
        """
        if 'ab_tests' not in self.usage_data or not self.usage_data['ab_tests']:
            return "No active A/B tests"
        
        output = ["🧪 Active A/B Tests:"]
        for test_id, data in self.usage_data['ab_tests'].items():
            variant = data['variant']
            metrics_count = len(data.get('metrics', {}))
            output.append(f"  • {test_id}: Variant {variant} ({metrics_count} metrics)")
        
        return "\n".join(output)
    
    # === MONETIZATION DASHBOARD ===
    
    def get_dashboard(self) -> dict:
        """
        Get comprehensive monetization dashboard data.
        
        Returns:
            dict: Dashboard data with usage, tier, tests, billing info
        """
        tier = self.usage_data['tier']
        calls_today = self.usage_data['api_calls_today']
        limit = self.limits[tier]['api_calls_per_day']
        
        # Calculate usage percentage
        usage_percent = (calls_today / limit * 100) if limit > 0 else 0
        
        # Billing info based on tier
        if tier == 'free':
            billing = {
                'plan': 'Free',
                'price': '$0/month',
                'upgrade_offer': 'Premium: $5/month (10x API calls)',
                'annual_savings': 'Annual: $48/year (20% off)'
            }
        else:
            billing = {
                'plan': 'Premium',
                'price': '$5/month',
                'benefits': ['500 API calls/day', '1GB storage', 'Priority support'],
                'annual_option': '$48/year (save $12)'
            }
        
        return {
            'tier': tier,
            'usage_today': calls_today,
            'usage_limit': limit,
            'usage_percent': round(usage_percent, 1),
            'total_calls': self.usage_data.get('total_api_calls', 0),
            'active_tests': len(self.usage_data.get('ab_tests', {})),
            'billing': billing,
            'features': self.limits[tier]['features']
        }
    
    def get_dashboard_text(self) -> str:
        """
        Get formatted text version of dashboard.
        
        Returns:
            str: Formatted dashboard
        """
        data = self.get_dashboard()
        
        output = ["💰 Monetization Dashboard"]
        output.append("=" * 50)
        output.append(f"\n🎯 Current Tier: {data['tier'].upper()}")
        output.append(f"📊 Usage: {data['usage_today']}/{data['usage_limit']} ({data['usage_percent']}%)")
        output.append(f"📈 Total API Calls: {data['total_calls']}")
        output.append(f"🧪 Active A/B Tests: {data['active_tests']}")
        
        output.append(f"\n💵 Billing:")
        billing = data['billing']
        for key, value in billing.items():
            if isinstance(value, list):
                output.append(f"  {key}: {', '.join(value)}")
            else:
                output.append(f"  {key}: {value}")
        
        return "\n".join(output)
    
    def get_tier_status(self):
        """
        Get current tier and usage status.
        
        Returns:
            dict: Tier status information with 'calls' and 'limit' keys
        """
        status = self.check_usage_limit()
        
        # Handle string response (limit exceeded)
        if isinstance(status, str):
            tier = self.usage_data['tier']
            limit = self.limits[tier]['api_calls_per_day']
            calls = self.usage_data.get('api_calls_today', self.usage_data.get('api_calls', 0))
            return {
                'tier': tier,
                'calls': calls,
                'limit': limit,
                'limit_reached': True,
                'remaining': 0
            }
        
        # Handle dict response
        return {
            'tier': self.usage_data['tier'],
            'calls': status['calls_used'],  # Use 'calls' key for test compatibility
            'limit': status['calls_limit'],  # Use 'limit' key for test compatibility
            'limit_reached': status['limit_reached'],
            'remaining': status['remaining']
        }
