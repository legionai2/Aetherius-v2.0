"""
Coverage boost tests targeting 60%+ on key features.
Focus: tasks.py, voice.py, privacy.py, proactive.py, summarizer.py, websearch.py
"""

import pytest
import os
import json
import tempfile
from unittest.mock import Mock, patch, MagicMock
from cryptography.fernet import Fernet


class TestTaskManager:
    """Tests for TaskManager - targeting 60%+ coverage."""
    
    @pytest.fixture
    def task_manager(self, tmp_path, monkeypatch):
        """Create TaskManager with temp directory (safe chdir with cleanup)."""
        monkeypatch.chdir(tmp_path)
        from jarvis.classes.tasks import TaskManager
        cipher = Fernet(Fernet.generate_key())
        tm = TaskManager(cipher)
        yield tm
        tasks_file = tmp_path / "tasks.enc"
        if tasks_file.exists():
            tasks_file.unlink()
    
    def test_add_task_basic(self, task_manager):
        """Test adding a basic task."""
        result = task_manager.add_task("Write tests")
        assert "Task #1 added" in result
        assert task_manager.get_pending_count() == 1
    
    def test_add_task_high_priority(self, task_manager):
        """Test adding high priority task."""
        result = task_manager.add_task("Urgent fix", priority="high")
        assert "[high]" in result
        assert task_manager.get_high_priority_count() == 1
    
    def test_add_task_with_recurrence(self, task_manager):
        """Test adding recurring task."""
        result = task_manager.add_task("Daily standup", recurrence={"freq": "daily"})
        assert "Recurs: daily" in result
    
    def test_list_tasks_empty(self, task_manager):
        """Test listing when no tasks exist."""
        result = task_manager.list_tasks()
        assert "No tasks found" in result
    
    def test_list_tasks_grouped_by_priority(self, task_manager):
        """Test tasks are grouped by priority."""
        task_manager.add_task("Low priority item", priority="low")
        task_manager.add_task("High priority item", priority="high")
        result = task_manager.list_tasks()
        assert "HIGH PRIORITY" in result
        assert "LOW PRIORITY" in result
    
    def test_complete_task_success(self, task_manager):
        """Test completing a task."""
        task_manager.add_task("Complete me")
        result = task_manager.complete_task(1)
        assert "completed" in result
        assert task_manager.get_pending_count() == 0
    
    def test_complete_task_already_done(self, task_manager):
        """Test completing already completed task."""
        task_manager.add_task("Done task")
        task_manager.complete_task(1)
        result = task_manager.complete_task(1)
        assert "already completed" in result
    
    def test_complete_task_not_found(self, task_manager):
        """Test completing non-existent task."""
        result = task_manager.complete_task(999)
        assert "not found" in result
    
    def test_delete_task_success(self, task_manager):
        """Test deleting a task."""
        task_manager.add_task("Delete me")
        result = task_manager.delete_task(1)
        assert "deleted" in result
        assert task_manager.get_pending_count() == 0
    
    def test_delete_task_not_found(self, task_manager):
        """Test deleting non-existent task."""
        result = task_manager.delete_task(999)
        assert "not found" in result
    
    def test_suggest_priority_urgent(self, task_manager):
        """Test priority suggestion for urgent keywords."""
        result = task_manager.suggest_priority("URGENT: fix production bug")
        assert result == "high"
    
    def test_suggest_priority_optional(self, task_manager):
        """Test priority suggestion for optional keywords."""
        result = task_manager.suggest_priority("maybe someday clean desk")
        assert result == "low"
    
    def test_suggest_priority_default(self, task_manager):
        """Test default priority suggestion."""
        result = task_manager.suggest_priority("regular task")
        assert result == "medium"
    
    def test_check_recurring_tasks(self, task_manager):
        """Test recurring task regeneration."""
        task_manager.add_task("Daily task", recurrence={"freq": "daily"})
        task_manager.complete_task(1)
        count = task_manager.check_recurring_tasks()
        assert count == 1
        assert task_manager.get_pending_count() == 1
    
    def test_all_tasks_completed_message(self, task_manager):
        """Test message when all tasks are done."""
        task_manager.add_task("One task")
        task_manager.complete_task(1)
        result = task_manager.list_tasks()
        assert "All tasks completed" in result


class TestVoiceHandler:
    """Tests for VoiceHandler - targeting 60%+ coverage."""
    
    @pytest.fixture
    def voice_handler(self):
        """Create VoiceHandler with mocked microphone."""
        with patch('jarvis.classes.voice.sr.Microphone') as mock_mic:
            mock_mic.return_value = MagicMock()
            from jarvis.classes.voice import VoiceHandler
            return VoiceHandler()
    
    def test_init_with_microphone(self, voice_handler):
        """Test initialization with available microphone."""
        assert voice_handler.enabled is True
        assert "aetherius" in voice_handler.wake_words
    
    def test_add_wake_word(self, voice_handler):
        """Test adding custom wake word."""
        voice_handler.add_wake_word("assistant")
        assert "assistant" in voice_handler.wake_words
    
    def test_add_wake_word_duplicate(self, voice_handler):
        """Test adding duplicate wake word is ignored."""
        initial_count = len(voice_handler.wake_words)
        voice_handler.add_wake_word("aetherius")
        assert len(voice_handler.wake_words) == initial_count
    
    def test_remove_wake_word(self, voice_handler):
        """Test removing a wake word."""
        voice_handler.remove_wake_word("jarvis")
        assert "jarvis" not in voice_handler.wake_words
    
    def test_remove_wake_word_last_blocked(self, voice_handler):
        """Test cannot remove last wake word."""
        voice_handler.wake_words = ["onlyone"]
        voice_handler.remove_wake_word("onlyone")
        assert "onlyone" in voice_handler.wake_words
    
    def test_contains_wake_word_true(self, voice_handler):
        """Test wake word detection returns True."""
        assert voice_handler._contains_wake_word("Hey Aetherius how are you") is True
    
    def test_contains_wake_word_false(self, voice_handler):
        """Test wake word detection returns False."""
        assert voice_handler._contains_wake_word("Hello world") is False
    
    def test_extract_command(self, voice_handler):
        """Test command extraction after wake word."""
        result = voice_handler._extract_command("aetherius what time is it")
        assert result == "what time is it"
    
    def test_extract_command_no_wake_word(self, voice_handler):
        """Test command extraction without wake word."""
        result = voice_handler._extract_command("random text here")
        assert result == "random text here"
    
    def test_listen_disabled(self, voice_handler):
        """Test listening returns None when disabled."""
        voice_handler.enabled = False
        result = voice_handler.listen_for_command()
        assert result is None
    
    def test_listen_wake_word_detected(self, voice_handler):
        """Test listen returns command when wake word detected."""
        import speech_recognition as sr
        mock_audio = MagicMock()
        with patch.object(voice_handler, 'microphone') as mock_mic:
            mock_mic.__enter__ = MagicMock(return_value=MagicMock())
            mock_mic.__exit__ = MagicMock(return_value=False)
            with patch.object(voice_handler.recognizer, 'adjust_for_ambient_noise'):
                with patch.object(voice_handler.recognizer, 'listen', return_value=mock_audio):
                    with patch.object(voice_handler.recognizer, 'recognize_google', return_value="aetherius what time is it"):
                        result = voice_handler.listen_for_command()
                        assert result == "what time is it"
    
    def test_listen_timeout_error(self, voice_handler):
        """Test listen handles timeout gracefully."""
        import speech_recognition as sr
        with patch.object(voice_handler, 'microphone') as mock_mic:
            mock_mic.__enter__ = MagicMock(return_value=MagicMock())
            mock_mic.__exit__ = MagicMock(return_value=False)
            with patch.object(voice_handler.recognizer, 'adjust_for_ambient_noise'):
                with patch.object(voice_handler.recognizer, 'listen', side_effect=sr.WaitTimeoutError()):
                    result = voice_handler.listen_for_command()
                    assert result is None
    
    def test_listen_unknown_value(self, voice_handler):
        """Test listen handles unrecognized speech."""
        import speech_recognition as sr
        mock_audio = MagicMock()
        with patch.object(voice_handler, 'microphone') as mock_mic:
            mock_mic.__enter__ = MagicMock(return_value=MagicMock())
            mock_mic.__exit__ = MagicMock(return_value=False)
            with patch.object(voice_handler.recognizer, 'adjust_for_ambient_noise'):
                with patch.object(voice_handler.recognizer, 'listen', return_value=mock_audio):
                    with patch.object(voice_handler.recognizer, 'recognize_google', side_effect=sr.UnknownValueError()):
                        result = voice_handler.listen_for_command()
                        assert result is None
    
    def test_listen_request_error_offline(self, voice_handler):
        """Test listen handles API errors in offline mode."""
        import speech_recognition as sr
        voice_handler.offline_mode = True
        mock_audio = MagicMock()
        with patch.object(voice_handler, 'microphone') as mock_mic:
            mock_mic.__enter__ = MagicMock(return_value=MagicMock())
            mock_mic.__exit__ = MagicMock(return_value=False)
            with patch.object(voice_handler.recognizer, 'adjust_for_ambient_noise'):
                with patch.object(voice_handler.recognizer, 'listen', return_value=mock_audio):
                    with patch.object(voice_handler.recognizer, 'recognize_google', side_effect=sr.RequestError("API down")):
                        result = voice_handler.listen_for_command()
                        assert result is None
    
    def test_listen_no_wake_word(self, voice_handler):
        """Test listen returns None when no wake word detected."""
        mock_audio = MagicMock()
        with patch.object(voice_handler, 'microphone') as mock_mic:
            mock_mic.__enter__ = MagicMock(return_value=MagicMock())
            mock_mic.__exit__ = MagicMock(return_value=False)
            with patch.object(voice_handler.recognizer, 'adjust_for_ambient_noise'):
                with patch.object(voice_handler.recognizer, 'listen', return_value=mock_audio):
                    with patch.object(voice_handler.recognizer, 'recognize_google', return_value="hello world"):
                        result = voice_handler.listen_for_command()
                        assert result is None


class TestPrivacyControls:
    """Tests for PrivacyControls - targeting 60%+ coverage."""
    
    @pytest.fixture
    def privacy(self, tmp_path):
        """Create PrivacyControls with temp settings file."""
        os.chdir(tmp_path)
        from jarvis.classes.privacy import PrivacyControls
        return PrivacyControls(settings_file='test_privacy.json')
    
    def test_default_settings(self, privacy):
        """Test default settings are loaded."""
        assert privacy.settings["offline_mode"] is False
        assert privacy.settings["data_wipe_protection"] is True
    
    def test_toggle_offline_mode(self, privacy):
        """Test toggling offline mode."""
        result = privacy.toggle("offline_mode")
        assert result["success"] is True
        assert result["value"] is True
    
    def test_toggle_unknown_feature(self, privacy):
        """Test toggling unknown feature fails."""
        result = privacy.toggle("fake_feature")
        assert result["success"] is False
        assert "Unknown feature" in result["message"]
    
    def test_get_status(self, privacy):
        """Test getting privacy status."""
        status = privacy.get_status()
        assert "settings" in status
        assert "offline_mode" in status
    
    def test_data_wipe_no_confirmation(self, privacy):
        """Test data wipe requires confirmation."""
        result = privacy.data_wipe(confirmation=False)
        assert result["success"] is False
        assert result["confirmation_required"] is True
    
    def test_data_wipe_protection_enabled(self, privacy):
        """Test data wipe blocked when protection enabled."""
        result = privacy.data_wipe(confirmation=True)
        assert result["success"] is False
        assert result["protection_enabled"] is True
    
    def test_data_wipe_success(self, privacy, tmp_path):
        """Test successful data wipe."""
        privacy.settings["data_wipe_protection"] = False
        privacy.save_settings()
        (tmp_path / "jarvis_key.key").write_text("test")
        result = privacy.data_wipe(confirmation=True)
        assert result["success"] is True
        assert result["files_deleted"] >= 0
    
    def test_enable_offline_mode(self, privacy):
        """Test enabling offline mode."""
        result = privacy.enable_offline_mode()
        assert result["success"] is True
        assert privacy.is_offline() is True
    
    def test_disable_offline_mode(self, privacy):
        """Test disabling offline mode."""
        privacy.enable_offline_mode()
        result = privacy.disable_offline_mode()
        assert result["success"] is True
        assert privacy.is_offline() is False
    
    def test_export_settings(self, privacy):
        """Test exporting settings as JSON."""
        exported = privacy.export_settings()
        parsed = json.loads(exported)
        assert "offline_mode" in parsed


class TestProactiveRoutine:
    """Tests for ProactiveRoutine - targeting 60%+ coverage."""
    
    @pytest.fixture
    def proactive(self):
        """Create ProactiveRoutine with mocks."""
        from jarvis.classes.proactive import ProactiveRoutine
        mock_briefing = Mock()
        mock_tasks = Mock()
        mock_tasks.tasks = []
        mock_habits = Mock()
        mock_habits.habits = []
        return ProactiveRoutine(mock_briefing, mock_tasks, mock_habits)
    
    def test_start_monitoring(self, proactive):
        """Test starting proactive monitoring."""
        result = proactive.start_monitoring()
        assert "activated" in result
        assert proactive.enabled is True
        proactive.stop_monitoring()
    
    def test_start_monitoring_already_running(self, proactive):
        """Test starting when already running."""
        proactive.start_monitoring()
        result = proactive.start_monitoring()
        assert "already running" in result
        proactive.stop_monitoring()
    
    def test_stop_monitoring(self, proactive):
        """Test stopping proactive monitoring."""
        proactive.start_monitoring()
        result = proactive.stop_monitoring()
        assert "deactivated" in result
        assert proactive.enabled is False
    
    def test_check_suggestions_many_tasks(self, proactive):
        """Test suggestions when many tasks pending."""
        proactive.tasks.tasks = [{"completed": False} for _ in range(10)]
        result = proactive.check_for_suggestions()
        assert "pending tasks" in result
    
    def test_check_suggestions_weak_habits(self, proactive):
        """Test suggestions for weak habits."""
        proactive.habits.habits = [{"name": "exercise", "streak": 1}]
        result = proactive.check_for_suggestions()
        assert "exercise" in result
    
    def test_set_morning_time_valid(self, proactive):
        """Test setting valid morning time."""
        result = proactive.set_morning_time("07:30")
        assert "07:30" in result
        assert proactive.morning_time == "07:30"
    
    def test_set_morning_time_invalid(self, proactive):
        """Test setting invalid morning time."""
        result = proactive.set_morning_time("invalid")
        assert "Invalid time format" in result


class TestDocumentSummarizer:
    """Tests for DocumentSummarizer - targeting 60%+ coverage."""
    
    @pytest.fixture
    def summarizer(self):
        """Create DocumentSummarizer with mock ask_grok."""
        from jarvis.classes.summarizer import DocumentSummarizer
        mock_grok = Mock(return_value="Summary of document")
        return DocumentSummarizer(mock_grok, offline_mode=False)
    
    def test_summarize_file_offline(self):
        """Test summarize file in offline mode."""
        from jarvis.classes.summarizer import DocumentSummarizer
        summarizer = DocumentSummarizer(Mock(), offline_mode=True)
        result = summarizer.summarize_file("test.txt")
        assert "Offline Mode" in result
    
    def test_summarize_file_not_found(self, summarizer):
        """Test summarize non-existent file."""
        result = summarizer.summarize_file("/nonexistent/file.txt")
        assert "File not found" in result
    
    def test_summarize_file_success(self, summarizer, tmp_path):
        """Test successful file summarization."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("This is test content for summarization.")
        result = summarizer.summarize_file(str(test_file))
        assert "Summary" in result
    
    def test_summarize_url_offline(self):
        """Test summarize URL in offline mode."""
        from jarvis.classes.summarizer import DocumentSummarizer
        summarizer = DocumentSummarizer(Mock(), offline_mode=True)
        result = summarizer.summarize_url("https://example.com")
        assert "Offline Mode" in result
    
    @patch('jarvis.classes.summarizer.requests.get')
    def test_summarize_url_success(self, mock_get, summarizer):
        """Test successful URL summarization."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "<html><body>Test content</body></html>"
        mock_get.return_value = mock_response
        result = summarizer.summarize_url("https://example.com")
        assert "Summary" in result
    
    @patch('jarvis.classes.summarizer.requests.get')
    def test_summarize_url_http_error(self, mock_get, summarizer):
        """Test URL summarization with HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        result = summarizer.summarize_url("https://example.com")
        assert "Failed to fetch" in result


class TestWebSearcher:
    """Tests for WebSearcher - targeting 60%+ coverage."""
    
    @pytest.fixture
    def searcher(self):
        """Create WebSearcher instance."""
        from jarvis.classes.websearch import WebSearcher
        return WebSearcher(offline_mode=False)
    
    def test_search_offline(self):
        """Test search in offline mode."""
        from jarvis.classes.websearch import WebSearcher
        searcher = WebSearcher(offline_mode=True)
        result = searcher.search("python programming")
        assert "Offline Mode" in result
    
    @patch('jarvis.classes.websearch.requests.get')
    def test_search_with_abstract(self, mock_get, searcher):
        """Test search returning abstract."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "Abstract": "Python is a programming language",
            "AbstractURL": "https://python.org"
        }
        mock_get.return_value = mock_response
        result = searcher.search("python")
        assert "Top Result" in result
        assert "programming language" in result
    
    @patch('jarvis.classes.websearch.requests.get')
    def test_search_with_related_topics(self, mock_get, searcher):
        """Test search returning related topics."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "Abstract": "",
            "RelatedTopics": [
                {"Text": "Python tutorial", "FirstURL": "https://docs.python.org"}
            ]
        }
        mock_get.return_value = mock_response
        result = searcher.search("python")
        assert "Related Topics" in result
    
    @patch('jarvis.classes.websearch.requests.get')
    def test_search_no_results(self, mock_get, searcher):
        """Test search with no results."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"Abstract": "", "RelatedTopics": []}
        mock_get.return_value = mock_response
        result = searcher.search("xyzabc123nonsense")
        assert "No instant results" in result
    
    def test_quick_search_offline(self):
        """Test quick search in offline mode."""
        from jarvis.classes.websearch import WebSearcher
        searcher = WebSearcher(offline_mode=True)
        result = searcher.quick_search("test")
        assert "Offline Mode" in result
    
    @patch('jarvis.classes.websearch.requests.get')
    def test_quick_search_with_abstract(self, mock_get, searcher):
        """Test quick search with abstract text."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "AbstractText": "Quick answer here",
            "AbstractURL": "https://example.com"
        }
        mock_get.return_value = mock_response
        result = searcher.quick_search("test query")
        assert "Quick answer" in result
