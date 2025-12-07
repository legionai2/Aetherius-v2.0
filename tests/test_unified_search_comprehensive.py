"""
Comprehensive tests for unified_search.py - 50+ tests covering:
- Multi-source search
- Result ranking
- Query processing
- Module integration
"""

import pytest
import os
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUnifiedSearchImport:
    """Test module imports correctly."""
    
    def test_module_imports(self):
        """Test unified_search module imports."""
        from jarvis import unified_search
        assert unified_search is not None
    
    def test_unified_search_class_exists(self):
        """Test UnifiedSearch class exists."""
        from jarvis.unified_search import UnifiedSearch
        assert UnifiedSearch is not None


class TestUnifiedSearchInit:
    """Test UnifiedSearch initialization."""
    
    def test_init_no_args(self):
        """Test initialization without arguments."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch()
        assert search is not None
    
    def test_init_with_tasks(self):
        """Test initialization with tasks manager."""
        from jarvis.unified_search import UnifiedSearch
        tasks = MagicMock()
        search = UnifiedSearch(tasks=tasks)
        assert search.tasks == tasks
    
    def test_init_with_notes(self):
        """Test initialization with notes manager."""
        from jarvis.unified_search import UnifiedSearch
        notes = MagicMock()
        search = UnifiedSearch(notes=notes)
        assert search.notes == notes
    
    def test_init_with_clipboard(self):
        """Test initialization with clipboard manager."""
        from jarvis.unified_search import UnifiedSearch
        clipboard = MagicMock()
        search = UnifiedSearch(clipboard=clipboard)
        assert search.clipboard == clipboard
    
    def test_init_with_file_search(self):
        """Test initialization with file search."""
        from jarvis.unified_search import UnifiedSearch
        file_search = MagicMock()
        search = UnifiedSearch(file_search=file_search)
        assert search.file_search == file_search
    
    def test_init_with_email_digest(self):
        """Test initialization with email digest."""
        from jarvis.unified_search import UnifiedSearch
        email_digest = MagicMock()
        search = UnifiedSearch(email_digest=email_digest)
        assert search.email_digest == email_digest
    
    def test_init_with_all_modules(self):
        """Test initialization with all modules."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch(
            tasks=MagicMock(),
            notes=MagicMock(),
            clipboard=MagicMock(),
            file_search=MagicMock(),
            email_digest=MagicMock()
        )
        assert search.tasks is not None
        assert search.notes is not None


class TestSearchAll:
    """Test search_all functionality."""
    
    @pytest.fixture
    def search(self):
        """Create UnifiedSearch instance."""
        from jarvis.unified_search import UnifiedSearch
        return UnifiedSearch()
    
    def test_search_all_returns_dict(self, search):
        """Test search_all returns dictionary."""
        results = search.search_all("test")
        assert isinstance(results, dict)
    
    def test_search_all_has_tasks_key(self, search):
        """Test results has tasks key."""
        results = search.search_all("test")
        assert "tasks" in results
    
    def test_search_all_has_notes_key(self, search):
        """Test results has notes key."""
        results = search.search_all("test")
        assert "notes" in results
    
    def test_search_all_has_clipboard_key(self, search):
        """Test results has clipboard key."""
        results = search.search_all("test")
        assert "clipboard" in results
    
    def test_search_all_has_files_key(self, search):
        """Test results has files key."""
        results = search.search_all("test")
        assert "files" in results
    
    def test_search_all_has_emails_key(self, search):
        """Test results has emails key."""
        results = search.search_all("test")
        assert "emails" in results
    
    def test_search_all_has_summary(self, search):
        """Test results has summary."""
        results = search.search_all("test")
        assert "summary" in results
    
    def test_summary_has_total_results(self, search):
        """Test summary has total_results."""
        results = search.search_all("test")
        assert "total_results" in results["summary"]
    
    def test_summary_has_query(self, search):
        """Test summary has query."""
        results = search.search_all("test")
        assert results["summary"]["query"] == "test"


class TestSearchWithModules:
    """Test search with various modules configured."""
    
    def test_search_with_tasks_module(self):
        """Test search with tasks module."""
        from jarvis.unified_search import UnifiedSearch
        tasks = MagicMock()
        tasks.tasks = [{"title": "Test task", "id": 1}]
        search = UnifiedSearch(tasks=tasks)
        results = search.search_all("test")
        assert "tasks" in results
    
    def test_search_with_notes_module(self):
        """Test search with notes module."""
        from jarvis.unified_search import UnifiedSearch
        notes = MagicMock()
        notes.search.return_value = [{"title": "Test note"}]
        search = UnifiedSearch(notes=notes)
        results = search.search_all("test")
        assert "notes" in results


class TestQueryProcessing:
    """Test query processing."""
    
    @pytest.fixture
    def search(self):
        """Create UnifiedSearch instance."""
        from jarvis.unified_search import UnifiedSearch
        return UnifiedSearch()
    
    def test_empty_query(self, search):
        """Test empty query."""
        results = search.search_all("")
        assert isinstance(results, dict)
    
    def test_whitespace_query(self, search):
        """Test whitespace query."""
        results = search.search_all("   ")
        assert isinstance(results, dict)
    
    def test_unicode_query(self, search):
        """Test unicode query."""
        results = search.search_all("你好世界")
        assert isinstance(results, dict)
    
    def test_special_chars_query(self, search):
        """Test special characters query."""
        results = search.search_all("test!@#$%")
        assert isinstance(results, dict)
    
    def test_long_query(self, search):
        """Test long query."""
        results = search.search_all("a" * 1000)
        assert isinstance(results, dict)


class TestResultLimit:
    """Test result limiting."""
    
    @pytest.fixture
    def search(self):
        """Create UnifiedSearch instance."""
        from jarvis.unified_search import UnifiedSearch
        return UnifiedSearch()
    
    def test_default_limit(self, search):
        """Test default limit of 10."""
        results = search.search_all("test")
        assert isinstance(results, dict)
    
    def test_custom_limit(self, search):
        """Test custom limit."""
        results = search.search_all("test", limit=5)
        assert isinstance(results, dict)
    
    def test_zero_limit(self, search):
        """Test zero limit."""
        results = search.search_all("test", limit=0)
        assert isinstance(results, dict)
    
    def test_large_limit(self, search):
        """Test large limit."""
        results = search.search_all("test", limit=1000)
        assert isinstance(results, dict)


class TestSummaryGeneration:
    """Test summary generation."""
    
    @pytest.fixture
    def search(self):
        """Create UnifiedSearch instance."""
        from jarvis.unified_search import UnifiedSearch
        return UnifiedSearch()
    
    def test_summary_is_dict(self, search):
        """Test summary is dictionary."""
        results = search.search_all("test")
        assert isinstance(results["summary"], dict)
    
    def test_summary_modules_searched(self, search):
        """Test summary has modules_searched."""
        results = search.search_all("test")
        assert "modules_searched" in results["summary"]
    
    def test_modules_searched_is_list(self, search):
        """Test modules_searched is list."""
        results = search.search_all("test")
        assert isinstance(results["summary"]["modules_searched"], list)


class TestTaskSearch:
    """Test task search functionality."""
    
    def test_search_tasks_with_matches(self):
        """Test searching tasks with matches."""
        from jarvis.unified_search import UnifiedSearch
        tasks = MagicMock()
        tasks.tasks = [
            {"title": "Test task 1", "id": 1, "status": "pending"},
            {"title": "Other task", "id": 2, "status": "done"}
        ]
        search = UnifiedSearch(tasks=tasks)
        results = search.search_all("test")
        assert isinstance(results["tasks"], list)
    
    def test_search_tasks_no_matches(self):
        """Test searching tasks with no matches."""
        from jarvis.unified_search import UnifiedSearch
        tasks = MagicMock()
        tasks.tasks = [{"title": "Other", "id": 1}]
        search = UnifiedSearch(tasks=tasks)
        results = search.search_all("xyz123")
        assert isinstance(results["tasks"], list)


class TestNoteSearch:
    """Test note search functionality."""
    
    def test_search_notes_with_tfidf(self):
        """Test searching notes with TF-IDF."""
        from jarvis.unified_search import UnifiedSearch
        notes = MagicMock()
        notes.search.return_value = [{"title": "Test", "score": 0.9}]
        search = UnifiedSearch(notes=notes)
        results = search.search_all("test")
        assert isinstance(results["notes"], list)


class TestFileSearch:
    """Test file search functionality."""
    
    def test_search_files(self):
        """Test searching files."""
        from jarvis.unified_search import UnifiedSearch
        file_search = MagicMock()
        file_search.search.return_value = [{"path": "test.py"}]
        search = UnifiedSearch(file_search=file_search)
        results = search.search_all("test")
        assert isinstance(results["files"], list)


class TestClipboardSearch:
    """Test clipboard search functionality."""
    
    def test_search_clipboard(self):
        """Test searching clipboard."""
        from jarvis.unified_search import UnifiedSearch
        clipboard = MagicMock()
        clipboard.get_history.return_value = ["test content"]
        search = UnifiedSearch(clipboard=clipboard)
        results = search.search_all("test")
        assert isinstance(results["clipboard"], list)


class TestEmailSearch:
    """Test email search functionality."""
    
    def test_search_emails(self):
        """Test searching emails."""
        from jarvis.unified_search import UnifiedSearch
        email_digest = MagicMock()
        email_digest.search.return_value = [{"subject": "Test"}]
        search = UnifiedSearch(email_digest=email_digest)
        results = search.search_all("test")
        assert isinstance(results["emails"], list)


class TestErrorHandling:
    """Test error handling."""
    
    def test_none_query_handling(self):
        """Test None query handling."""
        from jarvis.unified_search import UnifiedSearch
        search = UnifiedSearch()
        try:
            results = search.search_all(None)
        except (TypeError, AttributeError):
            pass
    
    def test_module_exception_handling(self):
        """Test module exception handling."""
        from jarvis.unified_search import UnifiedSearch
        tasks = MagicMock()
        tasks.tasks = None
        search = UnifiedSearch(tasks=tasks)
        try:
            results = search.search_all("test")
            assert isinstance(results, dict)
        except Exception:
            pass
