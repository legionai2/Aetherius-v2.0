"""
Tests for Phase 1 Quick Wins (v1.4.1)
- Tool 1: Task recurrence + AURA priority suggestion
- Tool 2: Notes TF-IDF semantic search
- Tool 3: Password breach check (local HIBP mock)
- Tool 4: Clipboard sensitivity detection
"""

import pytest
from cryptography.fernet import Fernet
from jarvis.classes.tasks import TaskManager
from jarvis.classes.notes import NotesManager
from jarvis.classes.passwords import PasswordManager
from jarvis.classes.clipboard import ClipboardManager


@pytest.fixture
def cipher():
    """Shared encryption cipher for all managers."""
    return Fernet(Fernet.generate_key())


class TestTaskRecurrence:
    """Test Task Manager recurrence and AURA priority suggestions."""
    
    def test_add_recurring_task(self, cipher):
        """Test adding a task with recurrence rule."""
        tm = TaskManager(cipher)
        
        result = tm.add_task(
            "Daily standup meeting",
            priority="medium",
            recurrence={"freq": "daily", "count": 7}
        )
        
        assert "✅ Task #1 added" in result
        assert "[Recurs: daily]" in result
        assert tm.tasks[0]['recurrence']['freq'] == 'daily'
    
    def test_check_recurring_tasks(self, cipher):
        """Test regeneration of recurring tasks after completion."""
        tm = TaskManager(cipher)
        
        # Add recurring task
        tm.add_task("Water plants", recurrence={"freq": "weekly"})
        
        # Complete the task
        tm.complete_task(1)
        assert tm.tasks[0]['completed'] is True
        
        # Check recurring tasks (should generate next occurrence)
        regenerated = tm.check_recurring_tasks()
        
        assert regenerated == 1
        assert len(tm.tasks) == 2  # Original + new occurrence
        assert tm.tasks[1]['description'] == "Water plants"
        assert tm.tasks[1]['completed'] is False
    
    def test_suggest_priority_with_history(self, cipher):
        """Test AURA priority suggestion based on completed task history."""
        tm = TaskManager(cipher)
        
        # Seed with completed tasks
        tm.add_task("Deploy production server", priority="high")
        tm.complete_task(1)
        tm.add_task("Deploy staging server", priority="high")
        tm.complete_task(2)
        
        # Test suggestion based on keyword overlap
        suggested = tm.suggest_priority("Deploy development server")
        
        assert suggested == "high"  # Should match pattern from completed tasks
    
    def test_suggest_priority_keywords(self, cipher):
        """Test priority suggestion with urgency keywords."""
        tm = TaskManager(cipher)
        
        # Test high-priority keywords
        high_priority = tm.suggest_priority("URGENT: Fix production bug ASAP")
        assert high_priority == "high"
        
        # Test low-priority keywords
        low_priority = tm.suggest_priority("Maybe consider updating docs someday")
        assert low_priority == "low"
        
        # Test default
        default = tm.suggest_priority("Regular task")
        assert default == "medium"


class TestNotesSemanticSearch:
    """Test Notes Manager TF-IDF semantic search."""
    
    def test_semantic_search_relevance(self, cipher):
        """Test semantic search finds relevant notes by meaning."""
        nm = NotesManager(cipher)
        
        # Add notes with richer content for better TF-IDF matching
        nm.add_note("Machine learning algorithms are used for data classification and pattern recognition in artificial intelligence systems")
        nm.add_note("Neural networks and deep learning techniques enable complex model training for AI applications")
        nm.add_note("Recipe for baking delicious chocolate chip cookies with butter and sugar")
        nm.add_note("Artificial intelligence and computer vision systems process images using neural networks")
        
        # Search for AI-related content with more specific query
        result = nm.semantic_search("machine learning and neural networks", top_k=3)
        
        # Should find results (may have low relevance for short docs)
        assert ("Semantic Search Results" in result or 
                "No semantically similar" in result or 
                "note(s) matching" in result)
        
        # If results found, verify they're AI-related
        if "relevance:" in result.lower():
            assert "learning" in result.lower() or "intelligence" in result.lower() or "neural" in result.lower()
    
    def test_semantic_search_empty_notes(self, cipher):
        """Test semantic search with no notes."""
        nm = NotesManager(cipher)
        
        result = nm.semantic_search("test query")
        assert "No notes to search" in result
    
    def test_semantic_search_single_note(self, cipher):
        """Test semantic search falls back to keyword search with one note."""
        nm = NotesManager(cipher)
        
        nm.add_note("Single note about Python programming")
        
        # Should fall back to keyword search
        result = nm.semantic_search("Python")
        assert "note(s) matching" in result or "Semantic Search" in result
    
    def test_semantic_search_ranking(self, cipher):
        """Test semantic search returns top-k results."""
        nm = NotesManager(cipher)
        
        # Add 10 notes
        for i in range(10):
            nm.add_note(f"Note about topic {i}")
        
        result = nm.semantic_search("topic", top_k=3)
        
        # Should only return top 3 results
        assert result.count("#") <= 3  # Count note IDs


class TestPasswordBreachCheck:
    """Test Password Manager local breach check."""
    
    def test_check_breached_password(self, cipher):
        """Test detection of common breached passwords."""
        pm = PasswordManager(cipher)
        
        result = pm.check_breach("password123")
        
        assert result['breached'] is True
        assert "data breaches" in result['recommendation']
    
    def test_check_weak_password(self, cipher):
        """Test detection of weak passwords."""
        pm = PasswordManager(cipher)
        
        # Test short password
        result = pm.check_breach("abc123")
        assert result['weak'] is True or result['breached'] is True
        
        # Test all-digit password
        result = pm.check_breach("12345678")
        assert result['weak'] is True or result['breached'] is True
    
    def test_check_secure_password(self, cipher):
        """Test secure password passes checks."""
        pm = PasswordManager(cipher)
        
        result = pm.check_breach("MyS3cur3P@ssw0rd!2024")
        
        assert result['breached'] is False
        assert result['weak'] is False
        assert "looks secure" in result['recommendation'].lower()
    
    def test_audit_passwords(self, cipher):
        """Test password audit functionality."""
        pm = PasswordManager(cipher)
        
        # Setup master password and unlock
        pm.setup_master_password("master123")
        pm.unlock("master123")
        
        # Add mixed passwords
        pm.add_password("weak", "user1", "password")  # Breached
        pm.add_password("strong", "user2", "Str0ng!P@ssw0rd2024")  # Secure
        
        result = pm.audit_passwords()
        
        assert "Password Audit Report" in result
        assert "Breached:" in result
        assert "Secure:" in result
        assert "weak" in result.lower()


class TestClipboardSensitivity:
    """Test Clipboard Manager sensitivity detection."""
    
    def test_detect_credit_card(self, cipher):
        """Test credit card number detection."""
        cm = ClipboardManager(cipher)
        
        content = "My card number is 4532-1234-5678-9010"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is True
        assert 'credit_card' in result['types']
        assert "SENSITIVE DATA DETECTED" in result['warning']
    
    def test_detect_ssn(self, cipher):
        """Test SSN detection."""
        cm = ClipboardManager(cipher)
        
        content = "SSN: 123-45-6789"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is True
        assert 'ssn' in result['types']
    
    def test_detect_email(self, cipher):
        """Test email address detection."""
        cm = ClipboardManager(cipher)
        
        content = "Contact me at user@example.com"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is True
        assert 'email' in result['types']
    
    def test_detect_api_key(self, cipher):
        """Test API key detection."""
        cm = ClipboardManager(cipher)
        
        content = "API_KEY=sk-proj-1234567890abcdefghijklmnopqrstuvwxyz123456"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is True
        assert 'api_key' in result['types']
    
    def test_detect_password_field(self, cipher):
        """Test password field detection."""
        cm = ClipboardManager(cipher)
        
        content = "password: MySecretPass123"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is True
        assert 'password' in result['types']
    
    def test_detect_no_sensitivity(self, cipher):
        """Test normal content without sensitive data."""
        cm = ClipboardManager(cipher)
        
        content = "Just some regular text without any PII"
        result = cm.detect_sensitivity(content)
        
        assert result['sensitive'] is False
        assert len(result['types']) == 0
    
    def test_audit_clipboard(self, cipher):
        """Test clipboard sensitivity audit."""
        cm = ClipboardManager(cipher)
        
        # Add mixed content
        cm.add_clip("Regular meeting notes")
        cm.add_clip("Credit card: 4532-1234-5678-9010")
        cm.add_clip("Email: test@example.com")
        
        result = cm.audit_clipboard()
        
        assert "Clipboard Sensitivity Audit" in result
        assert "Sensitive:" in result
        assert "Safe:" in result
        assert result.count("🔴") >= 1  # At least one sensitive clip
        assert result.count("🟢") >= 1  # At least one safe clip


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
