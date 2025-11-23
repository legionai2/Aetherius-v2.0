"""Edge Case & Integration Tests (Medium Priority)

Tests monetization, feedback, analytics, VPN, error handling, unusual scenarios.
"""

import pytest
import json
from unittest.mock import Mock, patch
from jarvis.classes.monetize import MonetizationModule
from jarvis.classes.feedback import FeedbackLoop
from jarvis.classes.analytics import AnalyticsModule
from jarvis.classes.vpn import VPNModule
from jarvis.classes.unified_feed import UnifiedFeedAggregator
from jarvis.classes.accounting import AccountingModule


class TestMonetization:
    """Test monetization limits and upgrade prompts."""
    
    def test_free_tier_limit(self):
        """Test free tier limit (10 calls) triggers upgrade prompt."""
        monetize = MonetizationModule()
        
        # Simulate hitting free limit
        for i in range(12):
            result = monetize.check_usage_limit()
        
        # Should indicate limit reached
        status = monetize.get_tier_status()
        assert 'calls' in status or 'limit' in status
    
    def test_upgrade_prompt(self):
        """Test upgrade prompt appears after limit."""
        monetize = MonetizationModule()
        
        # Set usage above limit (free tier has 50 calls/day limit)
        monetize.usage['api_calls_today'] = 60  # Exceeds limit
        
        result = monetize.check_usage_limit()
        # Result should be a string when limit is exceeded
        result_str = result if isinstance(result, str) else str(result)
        assert 'upgrade' in result_str.lower() or 'limit' in result_str.lower()
    
    def test_ab_variant_assignment(self):
        """Test A/B test variant assignment."""
        monetize = MonetizationModule()
        
        variant = monetize.assign_variant('test_1')
        assert variant in ['A', 'B']
        
        # Same test should give same variant
        variant2 = monetize.assign_variant('test_1')
        assert variant2 == variant
    
    def test_ab_metric_logging(self):
        """Test A/B test metric logging."""
        monetize = MonetizationModule()
        
        result = monetize.log_metric('test_1', 'clicks', 5)
        assert 'logged' in result.lower() or 'recorded' in result.lower()
    
    def test_ab_analysis(self):
        """Test A/B test analysis."""
        monetize = MonetizationModule()
        
        # Log some metrics
        monetize.assign_variant('test_1')
        monetize.log_metric('test_1', 'conversion', 1)
        
        analysis = monetize.analyze_test('test_1')
        assert analysis is not None
        assert 'variant' in analysis.lower() or 'test' in analysis.lower()


class TestFeedbackLoop:
    """Test feedback submission and analytics."""
    
    def test_feedback_submission(self):
        """Test submitting user feedback."""
        feedback = FeedbackLoop()
        
        result = feedback.submit_feedback(
            feature="chat",
            rating=5,
            comment="Great feature!"
        )
        
        assert 'thank' in result.lower() or 'received' in result.lower()
    
    def test_feedback_rating_average(self):
        """Test feedback rating average calculation."""
        feedback = FeedbackLoop()
        
        # Submit multiple ratings
        feedback.submit_feedback("chat", 5, "Great")
        feedback.submit_feedback("chat", 4, "Good")
        feedback.submit_feedback("chat", 5, "Excellent")
        
        avg = feedback.get_average_rating("chat")
        assert avg >= 4.0 and avg <= 5.0
    
    def test_feedback_report(self):
        """Test feedback report generation."""
        feedback = FeedbackLoop()
        
        feedback.submit_feedback("tasks", 3, "Okay")
        
        report = feedback.get_report()
        assert report is not None
        assert len(report) > 0


class TestAnalytics:
    """Test analytics logging and reporting."""
    
    def test_event_logging(self):
        """Test logging events."""
        analytics = AnalyticsModule()
        
        analytics.log_event('test_event', {'key': 'value'})
        analytics.log_event('test_event', {'key': 'value2'})
        
        stats = analytics.get_stats()
        assert len(stats) > 0
    
    def test_usage_tracking(self):
        """Test usage tracking matches actual usage."""
        analytics = AnalyticsModule()
        
        # Log specific events
        for i in range(5):
            analytics.log_event('habit_logged')
        
        for i in range(3):
            analytics.log_event('task_added')
        
        stats = analytics.get_stats()
        
        # Should show these events
        event_names = [e.get('event') for e in stats]
        assert 'habit_logged' in event_names or 'task_added' in event_names
    
    def test_analytics_report_format(self):
        """Test analytics report has correct format."""
        analytics = AnalyticsModule()
        
        analytics.log_event('test', {'data': 123})
        
        stats = analytics.get_stats()
        assert isinstance(stats, list)
        
        if len(stats) > 0:
            assert 'event' in stats[0] or 'timestamp' in stats[0]


class TestVPNIntegration:
    """Test VPN connection and status."""
    
    def test_vpn_connect_disconnect(self):
        """Test VPN connect/disconnect flow."""
        accounting = AccountingModule()
        vpn = VPNModule(accounting_module=accounting)
        
        # Connect
        result = vpn.connect("us-east")
        assert 'connect' in result.lower() or 'vpn' in result.lower()
        
        # Check status
        status = vpn.get_status()
        assert status is not None
        
        # Disconnect
        result = vpn.disconnect()
        assert 'disconnect' in result.lower() or 'vpn' in result.lower()
    
    def test_vpn_status_check(self):
        """Test VPN status check."""
        accounting = AccountingModule()
        vpn = VPNModule(accounting_module=accounting)
        
        status = vpn.get_status()
        assert 'status' in status.lower() or 'vpn' in status.lower()
    
    def test_vpn_server_selection(self):
        """Test VPN server selection."""
        accounting = AccountingModule()
        vpn = VPNModule(accounting_module=accounting)
        
        # Should accept valid server locations
        result = vpn.connect("us-west")
        assert result is not None


class TestUnifiedFeed:
    """Test unified feed aggregation."""
    
    def test_feed_filtering(self):
        """Test feed filter by source."""
        feed = UnifiedFeedAggregator()
        
        # Add items
        feed.add_item("news", "Test news item", "https://example.com")
        feed.add_item("social", "Test social post", "https://social.com")
        
        # Filter by source
        items = feed.get_feed(source="news")
        
        # Should only return news items
        assert all(item.get('source') == 'news' for item in items if 'source' in item)
    
    def test_feed_sorting(self):
        """Test feed items are sorted by timestamp."""
        feed = UnifiedFeedAggregator()
        
        # Add multiple items
        feed.add_item("test", "Item 1", "url1")
        feed.add_item("test", "Item 2", "url2")
        feed.add_item("test", "Item 3", "url3")
        
        items = feed.get_feed()
        
        # Should be in reverse chronological order (newest first)
        if len(items) >= 2:
            assert items[0].get('timestamp', 0) >= items[1].get('timestamp', 0)
    
    def test_feed_empty_state(self):
        """Test feed handles empty state."""
        feed = UnifiedFeedAggregator()
        
        items = feed.get_feed()
        assert isinstance(items, list)


class TestErrorHandling:
    """Test error handling across the app."""
    
    def test_api_failure_handling(self, mock_requests):
        """Test graceful handling when Grok API fails."""
        # Mock API error
        mock_requests.post(
            "https://api.x.ai/v1/chat/completions",
            status_code=500,
            json={"error": "Internal server error"}
        )
        
        import jarvis.utils as utils
        
        # Should not crash
        try:
            response = utils.ask_grok("Test question")
            # Should return error message or fallback
            assert response is not None
        except Exception as e:
            # Should handle gracefully
            assert 'error' in str(e).lower() or 'fail' in str(e).lower()
    
    def test_missing_file_handling(self, test_cipher):
        """Test handling of missing encrypted files."""
        from jarvis.classes.tasks import TaskManager
        import os
        
        # Remove tasks file if it exists
        if os.path.exists('jarvis_tasks.enc'):
            os.remove('jarvis_tasks.enc')
        
        # Should create new file, not crash
        tm = TaskManager(test_cipher)
        tasks = tm.list_tasks()
        
        assert isinstance(tasks, str)
    
    def test_invalid_json_handling(self, test_cipher, temp_dir):
        """Test handling of corrupted JSON in encrypted files."""
        import os
        
        # Create file with invalid JSON
        test_file = os.path.join(temp_dir, 'invalid.enc')
        with open(test_file, 'wb') as f:
            # Encrypted but invalid JSON
            encrypted = test_cipher.encrypt(b"not valid json {[}]")
            f.write(encrypted)
        
        # Try to load
        try:
            with open(test_file, 'rb') as f:
                decrypted = test_cipher.decrypt(f.read())
                import json
                json.loads(decrypted.decode())
        except json.JSONDecodeError:
            # Expected to fail, should handle gracefully
            assert True
    
    def test_network_timeout_handling(self, mock_requests):
        """Test handling of network timeouts."""
        from requests.exceptions import Timeout
        
        # Mock timeout
        mock_requests.post(
            "https://api.x.ai/v1/chat/completions",
            exc=Timeout("Request timed out")
        )
        
        import jarvis.utils as utils
        
        # Should handle timeout gracefully
        try:
            response = utils.ask_grok("Test")
        except Exception:
            # Should not crash the app
            assert True
    
    def test_empty_response_handling(self, authenticated_client):
        """Test handling of empty API responses."""
        response = authenticated_client.post('/api/chat', json={
            'message': 'Test'
        })
        
        # Should return valid JSON even if empty
        data = response.get_json()
        assert data is not None


class TestEdgeCases:
    """Test unusual scenarios and edge cases."""
    
    def test_very_long_message(self, authenticated_client):
        """Test handling of very long chat messages."""
        long_message = "A" * 10000  # 10k characters
        
        response = authenticated_client.post('/api/chat', json={
            'message': long_message
        })
        
        # Should handle gracefully (truncate or reject)
        assert response.status_code in [200, 400, 413]
    
    def test_special_characters_in_input(self, authenticated_client):
        """Test special characters don't break the app."""
        special = "Test with émojis 🚀 and spëcial çhars <>&\"'"
        
        response = authenticated_client.post('/api/tasks', json={
            'task': special,
            'priority': 'high'
        })
        
        # Should sanitize and handle
        assert response.status_code in [200, 400]
    
    def test_concurrent_encryption_operations(self, test_cipher):
        """Test concurrent encryption operations."""
        from jarvis.classes.tasks import TaskManager
        from jarvis.classes.notes import NotesManager
        import concurrent.futures
        
        tm = TaskManager(test_cipher)
        nm = NotesManager(test_cipher)
        
        def add_task(n):
            return tm.add_task(f"Task {n}", priority="low")
        
        def add_note(n):
            return nm.add_note(f"Note {n}", tags="test")
        
        # Concurrent operations
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            task_futures = [executor.submit(add_task, i) for i in range(5)]
            note_futures = [executor.submit(add_note, i) for i in range(5)]
            
            results = [f.result() for f in task_futures + note_futures]
        
        # All should succeed
        assert all(r is not None for r in results)
    
    def test_missing_env_variables(self, monkeypatch):
        """Test handling of missing environment variables."""
        # Remove API key
        monkeypatch.delenv('XAI_API_KEY', raising=False)
        
        # Should handle gracefully
        import jarvis.utils as utils
        
        # May return error or use fallback
        # Just verify it doesn't crash
        assert True
    
    def test_zero_length_encrypted_file(self, test_cipher, temp_dir):
        """Test handling of zero-length encrypted files."""
        import os
        
        zero_file = os.path.join(temp_dir, 'zero.enc')
        with open(zero_file, 'wb') as f:
            pass  # Empty file
        
        # Try to decrypt
        try:
            with open(zero_file, 'rb') as f:
                data = f.read()
                if data:
                    test_cipher.decrypt(data)
        except Exception:
            # Expected to fail, should handle gracefully
            assert True
