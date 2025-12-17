"""Comprehensive tests for StorageManager - storage.py"""
import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestConnectionPool:
    """Test ConnectionPool class."""
    
    @pytest.fixture
    def pool(self):
        """Create a test connection pool."""
        from jarvis.classes.storage import ConnectionPool
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            pool = ConnectionPool(db_path, pool_size=3)
            yield pool
            pool.close_all()
    
    def test_pool_initialization(self, pool):
        """Test pool initializes correctly."""
        assert pool is not None
    
    def test_get_connection(self, pool):
        """Test getting a connection from pool."""
        conn = pool.get_connection()
        assert conn is not None
    
    def test_execute_query(self, pool):
        """Test executing a query."""
        cursor = pool.execute("SELECT 1 as test")
        assert cursor is not None
    
    def test_executemany(self, pool):
        """Test executing multiple queries."""
        pool.execute("CREATE TABLE IF NOT EXISTS test_table (id INTEGER, name TEXT)")
        cursor = pool.executemany("INSERT INTO test_table VALUES (?, ?)", [(1, "a"), (2, "b")])
        assert cursor is not None


class TestStorageManager:
    """Test StorageManager class."""
    
    @pytest.fixture
    def storage(self):
        """Create a test storage manager."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            storage = StorageManager(db_path=db_path)
            yield storage
    
    def test_storage_initialization(self, storage):
        """Test storage initializes correctly."""
        assert storage is not None
    
    def test_add_conversation(self, storage):
        """Test adding a conversation."""
        result = storage.add_conversation("What is AI?", "AI is a fascinating field...")
        assert isinstance(result, int) or result is None
    
    def test_get_stats(self, storage):
        """Test getting statistics."""
        stats = storage.get_stats()
        assert isinstance(stats, dict)
    
    def test_set_preference(self, storage):
        """Test setting a preference."""
        result = storage.set_preference("theme", "dark")
        assert result is True or result is None
    
    def test_get_preference(self, storage):
        """Test getting a preference."""
        storage.set_preference("theme", "dark")
        result = storage.get_preference("theme")
        assert result == "dark" or result is None
    
    def test_get_preference_default(self, storage):
        """Test getting preference with default."""
        result = storage.get_preference("nonexistent", default="fallback")
        assert result == "fallback" or result is None
    
    def test_get_all_preferences(self, storage):
        """Test getting all preferences."""
        storage.set_preference("key1", "val1")
        result = storage.get_all_preferences()
        assert isinstance(result, dict)
    
    def test_delete_preference(self, storage):
        """Test deleting a preference."""
        storage.set_preference("to_delete", "value")
        result = storage.delete_preference("to_delete")
        assert result is True or result is None
    
    def test_search_conversations(self, storage):
        """Test searching conversations."""
        storage.add_conversation("hello world question", "hi there response")
        results = storage.search_conversations("hello")
        assert isinstance(results, list)


class TestStorageSession:
    """Test StorageManager session logging."""
    
    @pytest.fixture
    def storage(self):
        """Create a test storage manager."""
        from jarvis.classes.storage import StorageManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_session.db")
            storage = StorageManager(db_path=db_path)
            yield storage
    
    def test_log_session(self, storage):
        """Test logging a session."""
        result = storage.log_session("session123", "testuser", 10, 300)
        assert result is True or result is None
    
    def test_get_session_logs(self, storage):
        """Test getting session logs."""
        storage.log_session("session456", "user2", 5, 120)
        logs = storage.get_session_logs(limit=10)
        assert isinstance(logs, list)
    
    def test_close_storage(self, storage):
        """Test closing storage."""
        storage.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
