"""
Tests for various utility modules to increase coverage.

Tests for: VoiceHandler, Timer, Clipboard, FileSearch, etc.
"""

import pytest
from jarvis.classes.voice import VoiceHandler
from jarvis.classes.timer import TimerModule
from jarvis.classes.clipboard import ClipboardManager
from jarvis.classes.filesearch import FileSearcher
from cryptography.fernet import Fernet
import os
import tempfile


@pytest.fixture
def test_cipher():
    """Generate test cipher."""
    return Fernet(Fernet.generate_key())


class TestVoiceHandler:
    """Test voice command handler."""
    
    def test_voice_init(self):
        """Test voice handler initialization."""
        voice = VoiceHandler()
        assert voice is not None
        # enabled might be False if no microphone
        assert isinstance(voice.enabled, bool)
    
    def test_voice_disabled_returns_none(self):
        """Test disabled voice handler returns None."""
        voice = VoiceHandler()
        if not voice.enabled:
            result = voice.listen_for_command()
            assert result is None


class TestTimerModule:
    """Test timer and Pomodoro functionality."""
    
    def test_timer_init(self):
        """Test timer initialization."""
        timer = TimerModule()
        assert timer is not None
    
    def test_start_timer(self):
        """Test starting a timer."""
        timer = TimerModule()
        result = timer.start_timer(1)  # 1 minute
        assert result is not None
        assert isinstance(result, str)
    
    def test_timer_negative_duration(self):
        """Test timer with negative duration."""
        timer = TimerModule()
        result = timer.start_timer(-5)
        assert result is not None
        # Should handle gracefully
    
    def test_timer_zero_duration(self):
        """Test timer with zero duration."""
        timer = TimerModule()
        result = timer.start_timer(0)
        assert result is not None


class TestClipboardManager:
    """Test clipboard history management."""
    
    def test_clipboard_init(self, test_cipher):
        """Test clipboard initialization."""
        clipboard = ClipboardManager(test_cipher)
        assert clipboard is not None
    
    def test_add_clip(self, test_cipher):
        """Test adding to clipboard."""
        clipboard = ClipboardManager(test_cipher)
        result = clipboard.add_clip("Test content")
        assert result is not None
        assert isinstance(result, str)
        assert "📋" in result or "clipboard" in result.lower()
    
    def test_search_history(self, test_cipher):
        """Test clipboard history search."""
        clipboard = ClipboardManager(test_cipher)
        clipboard.add_clip("Important item 1")
        clipboard.add_clip("Item 2")
        clipboard.add_clip("Important item 3")
        
        result = clipboard.search_history("Important")
        assert result is not None
        assert isinstance(result, str)
    
    def test_clipboard_empty_content(self, test_cipher):
        """Test adding empty string."""
        clipboard = ClipboardManager(test_cipher)
        result = clipboard.add_clip("")
        assert result is not None


class TestFileSearcher:
    """Test file searching functionality."""
    
    def test_filesearch_init(self):
        """Test file searcher initialization."""
        searcher = FileSearcher()
        assert searcher is not None
    
    def test_search_by_name_nonexistent(self):
        """Test searching for non-existent file."""
        searcher = FileSearcher()
        result = searcher.search_by_name("nonexistent_file_xyz123.txt")
        assert result is not None
        assert isinstance(result, str)
    
    def test_search_by_name_readme(self):
        """Test searching for README file."""
        searcher = FileSearcher()
        result = searcher.search_by_name("README.md", directory=".")
        assert result is not None
        assert isinstance(result, str)
    
    def test_search_validation(self):
        """Test search input validation."""
        searcher = FileSearcher()
        # Test directory traversal prevention
        result = searcher.search_by_name("../etc/passwd")
        assert result is not None
        assert "❌" in result or "invalid" in result.lower()


class TestModuleIntegration:
    """Test module integration and interactions."""
    
    def test_multiple_clipboard_operations(self, test_cipher):
        """Test multiple clipboard operations in sequence."""
        clipboard = ClipboardManager(test_cipher)
        
        # Perform multiple operations
        result1 = clipboard.add_clip("First")
        result2 = clipboard.add_clip("Second")
        history = clipboard.search_history("First")
        result3 = clipboard.add_clip("Third")
        
        # Should not crash and return valid results
        assert all(r is not None for r in [result1, result2, history, result3])
    
    def test_timer_multiple_starts(self):
        """Test starting timer multiple times."""
        timer = TimerModule()
        
        result1 = timer.start_timer(1)
        result2 = timer.start_timer(2)
        result3 = timer.start_timer(3)
        
        # All should return valid results
        assert all(r is not None for r in [result1, result2, result3])
    
    def test_file_search_multiple_queries(self):
        """Test multiple file searches."""
        searcher = FileSearcher()
        
        queries = ["README.md", "main.py", "app.py", "nonexistent.txt"]
        results = [searcher.search_by_name(q) for q in queries]
        
        # All should return string results
        assert all(isinstance(r, str) for r in results)


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_clipboard_large_content(self, test_cipher):
        """Test clipboard with large content."""
        clipboard = ClipboardManager(test_cipher)
        large_content = "A" * 10000  # 10KB of text
        result = clipboard.add_clip(large_content)
        assert result is not None
    
    def test_clipboard_special_characters(self, test_cipher):
        """Test clipboard with special characters."""
        clipboard = ClipboardManager(test_cipher)
        special_content = "Test\n\t\rSpecial"
        result = clipboard.add_clip(special_content)
        assert result is not None
    
    def test_file_search_wildcard(self):
        """Test file search with wildcard characters."""
        searcher = FileSearcher()
        result = searcher.search_by_name("*.md")
        assert result is not None
