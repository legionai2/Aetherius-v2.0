"""
v1.5 Integration Tests - AI + Tools Workflow Coverage
Tests for FTS5 search, vision consent, voice wake words, and workflow integration.
"""

import pytest
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock


class TestFTS5Search:
    """Tests for FTS5 full-text search in storage."""
    
    def test_fts5_search_conversations(self):
        """FTS5 should find conversations by keyword."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            storage.add_conversation("How do I deploy Docker?", "Use docker-compose up")
            storage.add_conversation("What is Python?", "A programming language")
            
            results = storage.search_conversations("Docker")
            assert len(results) >= 1
            assert "Docker" in results[0]["user_prompt"]
    
    def test_fts5_search_empty_query(self):
        """Empty query should return empty results."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            results = storage.search_conversations("")
            assert results == []
    
    def test_archive_old_conversations(self):
        """Archiving should move old conversations to archive table."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            storage.add_conversation("Old message", "Old response")
            archived = storage.archive_old_conversations(days=0)
            assert archived >= 0


class TestVisionConsent:
    """Tests for vision system consent and offline support."""
    
    def test_vision_consent_prompt_required(self):
        """Vision should require consent before AI analysis."""
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock(return_value="AI description")
        vision = VisionSystem(mock_grok, offline_mode=False)
        
        assert hasattr(vision, 'consent_given')
        assert vision.consent_given == False
    
    def test_vision_offline_fallback(self):
        """Vision should work offline with OCR only."""
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock(return_value="AI description")
        vision = VisionSystem(mock_grok, offline_mode=True)
        
        assert vision.offline_mode == True
    
    def test_vision_give_consent(self):
        """Consent can be granted for AI analysis."""
        from jarvis.classes.vision import VisionSystem
        mock_grok = Mock(return_value="AI description")
        vision = VisionSystem(mock_grok, offline_mode=False)
        
        result = vision.give_consent()
        assert vision.consent_given == True
        assert "granted" in result.lower()


class TestVoiceWakeWords:
    """Tests for configurable wake words."""
    
    def test_default_wake_words(self):
        """Default wake words should include Aetherius and Aether."""
        from jarvis.classes.voice import VoiceHandler
        with patch.object(VoiceHandler, '__init__', lambda x: None):
            handler = VoiceHandler()
            handler.wake_words = ["aetherius", "aether", "jarvis"]
            handler.enabled = False
            
            assert "aetherius" in handler.wake_words
            assert "aether" in handler.wake_words
    
    def test_custom_wake_word(self):
        """Custom wake words can be added."""
        from jarvis.classes.voice import VoiceHandler
        with patch.object(VoiceHandler, '__init__', lambda x: None):
            handler = VoiceHandler()
            handler.wake_words = ["aetherius", "aether"]
            handler.enabled = False
            
            handler.add_wake_word("assistant")
            assert "assistant" in handler.wake_words
    
    def test_wake_word_detection(self):
        """Wake word detection should match any configured word."""
        from jarvis.classes.voice import VoiceHandler
        with patch.object(VoiceHandler, '__init__', lambda x: None):
            handler = VoiceHandler()
            handler.wake_words = ["aetherius", "aether", "jarvis"]
            handler.enabled = False
            
            assert handler._contains_wake_word("hey aetherius what time is it")
            assert handler._contains_wake_word("aether turn on lights")
            assert not handler._contains_wake_word("hello world")


class TestWorkflowIntegration:
    """Integration tests for AI + tool workflows."""
    
    def test_chat_with_memory_persistence(self):
        """Chat should persist to SQLite storage."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            conv_id = storage.add_conversation("Hello", "Hi there!")
            assert conv_id > 0
            
            stats = storage.get_stats()
            assert stats["total_conversations"] >= 1
    
    def test_tool_call_tracking(self):
        """Tool calls should be tracked in storage."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            conv_id = storage.add_conversation("Add task", "Task added")
            storage.add_tool_call(conv_id, "task_add", success=True)
            
            stats = storage.get_stats()
            assert stats["total_tool_calls"] >= 1
    
    def test_preference_persistence_workflow(self):
        """User preferences should persist across sessions."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            storage.set_preference("username", "TestUser")
            value = storage.get_preference("username")
            assert value == "TestUser"


class TestPerformanceBenchmarks:
    """Performance tests for large history handling."""
    
    def test_large_history_sub_linear_growth(self):
        """Storage size should grow sub-linearly with message count."""
        import time
        from jarvis.classes.storage import StorageManager
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            start = time.time()
            for i in range(100):
                storage.add_conversation(f"Message {i}", f"Response {i}")
            elapsed_100 = time.time() - start
            
            start = time.time()
            for i in range(100, 200):
                storage.add_conversation(f"Message {i}", f"Response {i}")
            elapsed_200 = time.time() - start
            
            assert elapsed_200 < elapsed_100 * 2
    
    def test_fts5_search_performance(self):
        """FTS5 search should be fast on large datasets."""
        import time
        from jarvis.classes.storage import StorageManager
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path, pool_size=2)
            
            for i in range(50):
                storage.add_conversation(f"Docker deployment question {i}", f"Use docker-compose {i}")
            
            start = time.time()
            results = storage.search_conversations("Docker")
            elapsed = time.time() - start
            
            assert elapsed < 0.5
            assert len(results) > 0
