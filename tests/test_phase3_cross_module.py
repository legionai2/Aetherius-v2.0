"""
Tests for Phase 3 Cross-Module Wins (v1.4.1)
- Cross-Module 1: Unified Search across tasks/notes/files/clipboard/emails
- Cross-Module 2: Offline Sync Queue for batch synchronization
- Cross-Module 3: Privacy Dashboard for security audits
"""

import pytest
import os
from cryptography.fernet import Fernet
from jarvis.unified_search import UnifiedSearch
from jarvis.system.sync import OfflineSyncQueue
from jarvis.system.privacy_dashboard import PrivacyDashboard
from jarvis.classes.tasks import TaskManager
from jarvis.classes.notes import NotesManager
from jarvis.classes.clipboard import ClipboardManager
from unittest.mock import Mock


@pytest.fixture
def cipher():
    """Shared encryption cipher."""
    return Fernet(Fernet.generate_key())


@pytest.fixture
def cleanup_sync_queue():
    """Cleanup sync queue file after tests."""
    yield
    if os.path.exists("sync_queue.enc"):
        os.remove("sync_queue.enc")


class TestUnifiedSearch:
    """Test Unified Search across modules (Cross-Module 1)."""
    
    def test_unified_search_init(self, cipher):
        """Test unified search initialization."""
        tasks = TaskManager(cipher)
        notes = NotesManager(cipher)
        
        search = UnifiedSearch(tasks=tasks, notes=notes)
        
        assert search.tasks is tasks
        assert search.notes is notes
    
    def test_search_all_structure(self, cipher):
        """Test search_all returns correct structure."""
        tasks = TaskManager(cipher)
        notes = NotesManager(cipher)
        clipboard = ClipboardManager(cipher)
        
        search = UnifiedSearch(tasks=tasks, notes=notes, clipboard=clipboard)
        
        results = search.search_all("test query")
        
        assert "tasks" in results
        assert "notes" in results
        assert "clipboard" in results
        assert "files" in results
        assert "summary" in results
        assert "total_results" in results["summary"]
    
    def test_search_tasks(self, cipher):
        """Test searching across tasks."""
        tasks = TaskManager(cipher)
        tasks.add_task("Write documentation")
        tasks.add_task("Fix bug in search")
        
        search = UnifiedSearch(tasks=tasks)
        
        results = search.search_all("documentation")
        
        assert len(results["tasks"]) > 0
        assert "documentation" in results["tasks"][0]["description"].lower()
    
    def test_search_notes(self, cipher):
        """Test searching across notes."""
        notes = NotesManager(cipher)
        notes.add_note("Meeting notes about project planning")
        notes.add_note("Shopping list")
        
        search = UnifiedSearch(notes=notes)
        
        results = search.search_all("meeting")
        
        assert len(results["notes"]) > 0
    
    def test_search_clipboard(self, cipher):
        """Test searching across clipboard."""
        clipboard = ClipboardManager(cipher)
        clipboard.add_clip("Important API key: sk-test-123")
        clipboard.add_clip("Random text")
        
        search = UnifiedSearch(clipboard=clipboard)
        
        results = search.search_all("API")
        
        assert len(results["clipboard"]) > 0
    
    def test_format_results(self, cipher):
        """Test formatting search results."""
        tasks = TaskManager(cipher)
        tasks.add_task("Test task")
        
        search = UnifiedSearch(tasks=tasks)
        
        results = search.search_all("Test")
        formatted = search.format_results(results)
        
        assert "Unified Search Results" in formatted
        assert "Test" in formatted
    
    def test_search_limit(self, cipher):
        """Test search result limiting."""
        tasks = TaskManager(cipher)
        for i in range(20):
            tasks.add_task(f"Task {i}")
        
        search = UnifiedSearch(tasks=tasks)
        
        results = search.search_all("Task", limit=5)
        
        assert len(results["tasks"]) <= 5


class TestOfflineSyncQueue:
    """Test Offline Sync Queue (Cross-Module 2)."""
    
    def test_sync_queue_init(self, cipher, cleanup_sync_queue):
        """Test sync queue initialization."""
        queue = OfflineSyncQueue(cipher)
        
        assert queue.queue == []
    
    def test_add_change(self, cipher, cleanup_sync_queue):
        """Test adding changes to queue."""
        queue = OfflineSyncQueue(cipher)
        
        change_id = queue.add_change(
            module="tasks",
            operation="create",
            data={"description": "New task"}
        )
        
        assert change_id is not None
        assert len(queue.queue) == 1
        assert queue.queue[0]["module"] == "tasks"
        assert queue.queue[0]["synced"] is False
    
    def test_get_pending(self, cipher, cleanup_sync_queue):
        """Test getting pending changes."""
        queue = OfflineSyncQueue(cipher)
        
        queue.add_change("tasks", "create", {"desc": "Task 1"})
        queue.add_change("notes", "update", {"content": "Note"})
        
        pending = queue.get_pending()
        
        assert len(pending) == 2
        
        # Test module filter
        task_pending = queue.get_pending(module="tasks")
        assert len(task_pending) == 1
        assert task_pending[0]["module"] == "tasks"
    
    def test_mark_synced(self, cipher, cleanup_sync_queue):
        """Test marking changes as synced."""
        queue = OfflineSyncQueue(cipher)
        
        change_id = queue.add_change("tasks", "create", {"desc": "Task"})
        
        success = queue.mark_synced(change_id)
        
        assert success is True
        assert queue.queue[0]["synced"] is True
        assert "synced_at" in queue.queue[0]
    
    def test_clear_synced(self, cipher, cleanup_sync_queue):
        """Test clearing synced changes."""
        queue = OfflineSyncQueue(cipher)
        
        id1 = queue.add_change("tasks", "create", {"desc": "Task 1"})
        id2 = queue.add_change("tasks", "create", {"desc": "Task 2"})
        
        queue.mark_synced(id1)
        
        cleared = queue.clear_synced()
        
        assert cleared == 1
        assert len(queue.queue) == 1
    
    def test_get_stats(self, cipher, cleanup_sync_queue):
        """Test sync queue statistics."""
        queue = OfflineSyncQueue(cipher)
        
        queue.add_change("tasks", "create", {"desc": "Task 1"})
        queue.add_change("notes", "update", {"content": "Note"})
        id3 = queue.add_change("tasks", "delete", {"id": 1})
        queue.mark_synced(id3)
        
        stats = queue.get_stats()
        
        assert stats["total_changes"] == 3
        assert stats["pending"] == 2
        assert stats["synced"] == 1
        assert stats["by_module"]["tasks"] == 1  # Only pending tasks
        assert stats["by_module"]["notes"] == 1
    
    def test_format_stats(self, cipher, cleanup_sync_queue):
        """Test formatting sync stats."""
        queue = OfflineSyncQueue(cipher)
        
        queue.add_change("tasks", "create", {"desc": "Task"})
        
        formatted = queue.format_stats()
        
        assert "Offline Sync Queue" in formatted
        assert "Pending: 1" in formatted


class TestPrivacyDashboard:
    """Test Privacy Dashboard (Cross-Module 3)."""
    
    def test_privacy_dashboard_init(self):
        """Test privacy dashboard initialization."""
        dashboard = PrivacyDashboard()
        
        assert dashboard.checks == []
    
    def test_run_audit(self):
        """Test running privacy audit."""
        dashboard = PrivacyDashboard()
        
        results = dashboard.run_audit()
        
        assert "timestamp" in results
        assert "checks" in results
        assert "score" in results
        assert "max_score" in results
        assert "recommendations" in results
        assert len(results["checks"]) > 0
    
    def test_audit_checks_present(self):
        """Test all required checks are present."""
        dashboard = PrivacyDashboard()
        
        results = dashboard.run_audit()
        
        check_names = [check["name"] for check in results["checks"]]
        
        assert "File Permissions" in check_names
        assert "Data Encryption" in check_names
        assert "Git Privacy" in check_names
        assert "Sensitive File Detection" in check_names
        assert "Key Rotation" in check_names
    
    def test_check_structure(self):
        """Test audit check structure."""
        dashboard = PrivacyDashboard()
        
        results = dashboard.run_audit()
        
        for check in results["checks"]:
            assert "name" in check
            assert "status" in check
            assert "details" in check
            assert "issues" in check
            assert check["status"] in ["pass", "warn", "fail"]
    
    def test_format_audit(self):
        """Test formatting audit results."""
        dashboard = PrivacyDashboard()
        
        results = dashboard.run_audit()
        formatted = dashboard.format_audit(results)
        
        assert "Privacy & Security Audit" in formatted
        assert "Overall Score" in formatted
        assert "Checks:" in formatted
        assert "Recommendations:" in formatted
    
    def test_score_calculation(self):
        """Test audit score calculation."""
        dashboard = PrivacyDashboard()
        
        results = dashboard.run_audit()
        
        assert results["score"] >= 0
        assert results["score"] <= results["max_score"]
        assert results["max_score"] > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
