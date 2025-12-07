"""
Comprehensive tests for jarvis/classes/storage.py
Tests ConnectionPool, StorageManager, and database operations.
"""

import pytest
import os
import sqlite3
import tempfile
import threading

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.classes.storage import ConnectionPool, StorageManager


class TestConnectionPool:
    """Test database connection pool."""
    
    @pytest.fixture
    def temp_db(self):
        """Create temporary database file."""
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        for suffix in ['', '-wal', '-shm']:
            p = path + suffix
            if os.path.exists(p):
                os.unlink(p)
    
    def test_pool_initialization(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=3)
        assert len(pool._pool) == 3
        pool.close_all()
    
    def test_get_connection(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=3)
        with pool.get_connection() as conn:
            assert conn is not None
            cursor = conn.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1
        pool.close_all()
    
    def test_connection_reuse(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=3)
        with pool.get_connection() as conn:
            pass
        assert len(pool._pool) >= 1
        pool.close_all()
    
    def test_wal_mode_enabled(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=1)
        with pool.get_connection() as conn:
            cursor = conn.execute("PRAGMA journal_mode")
            result = cursor.fetchone()
            assert result[0].lower() == 'wal'
        pool.close_all()
    
    def test_concurrent_connections(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=5)
        results = []
        
        def worker(i):
            with pool.get_connection() as conn:
                cursor = conn.execute(f"SELECT {i}")
                results.append(cursor.fetchone()[0])
        
        threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 5
        pool.close_all()
    
    def test_row_factory(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=1)
        with pool.get_connection() as conn:
            conn.execute("CREATE TABLE test (id INTEGER, name TEXT)")
            conn.execute("INSERT INTO test VALUES (1, 'test')")
            cursor = conn.execute("SELECT * FROM test")
            row = cursor.fetchone()
            assert row['id'] == 1
            assert row['name'] == 'test'
        pool.close_all()
    
    def test_execute_query(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=2)
        cursor = pool.execute("SELECT 1 + 1 as result")
        result = cursor.fetchone()
        assert result['result'] == 2
        pool.close_all()
    
    def test_executemany(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=2)
        pool.execute("CREATE TABLE test (id INTEGER, name TEXT)")
        data = [(1, 'a'), (2, 'b'), (3, 'c')]
        pool.executemany("INSERT INTO test VALUES (?, ?)", data)
        cursor = pool.execute("SELECT COUNT(*) as cnt FROM test")
        result = cursor.fetchone()
        assert result['cnt'] == 3
        pool.close_all()
    
    def test_close_all(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=3)
        pool.close_all()
        assert len(pool._pool) == 0


class TestStorageManager:
    """Test StorageManager class."""
    
    @pytest.fixture
    def temp_db(self):
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        for suffix in ['', '-wal', '-shm']:
            p = path + suffix
            if os.path.exists(p):
                os.unlink(p)
    
    @pytest.fixture
    def storage(self, temp_db):
        return StorageManager(temp_db)
    
    def test_init(self, storage):
        assert storage is not None
        assert storage.pool is not None
    
    def test_schema_created(self, storage):
        with storage.pool.get_connection() as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row['name'] for row in cursor.fetchall()]
            assert 'conversations' in tables
            assert 'user_preferences' in tables
    
    def test_add_conversation(self, storage):
        conv_id = storage.add_conversation("Hello", "Hi there!")
        assert conv_id is not None
        assert isinstance(conv_id, int)
    
    def test_add_conversation_with_metadata(self, storage):
        metadata = {"source": "test", "version": "1.0"}
        conv_id = storage.add_conversation("Test prompt", "Test response", metadata=metadata)
        assert conv_id is not None
    
    def test_add_tool_call(self, storage):
        conv_id = storage.add_conversation("Test", "Response")
        storage.add_tool_call(conv_id, "test_tool", success=True)
        stats = storage.get_stats()
        assert stats['total_tool_calls'] >= 1
    
    def test_get_stats(self, storage):
        storage.add_conversation("Q1", "A1")
        storage.add_conversation("Q2", "A2")
        stats = storage.get_stats()
        assert stats['total_conversations'] >= 2
        assert 'total_size_bytes' in stats
    
    def test_set_preference(self, storage):
        result = storage.set_preference("theme", "dark")
        assert result == True
    
    def test_get_preference(self, storage):
        storage.set_preference("theme", "dark")
        result = storage.get_preference("theme")
        assert result == "dark"
    
    def test_get_preference_default(self, storage):
        result = storage.get_preference("nonexistent", default="fallback")
        assert result == "fallback"
    
    def test_set_preference_overwrite(self, storage):
        storage.set_preference("key", "value1")
        storage.set_preference("key", "value2")
        result = storage.get_preference("key")
        assert result == "value2"
    
    def test_get_all_preferences(self, storage):
        storage.set_preference("key1", "val1")
        storage.set_preference("key2", "val2")
        prefs = storage.get_all_preferences()
        assert "key1" in prefs
        assert "key2" in prefs
    
    def test_delete_preference(self, storage):
        storage.set_preference("to_delete", "value")
        result = storage.delete_preference("to_delete")
        assert result == True
        assert storage.get_preference("to_delete") is None
    
    def test_search_conversations(self, storage):
        storage.add_conversation("Python programming", "Python is great!")
        results = storage.search_conversations("Python", limit=5)
        assert isinstance(results, list)


class TestStorageManagerAdvanced:
    """Advanced StorageManager tests."""
    
    @pytest.fixture
    def temp_db(self):
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        for suffix in ['', '-wal', '-shm']:
            p = path + suffix
            if os.path.exists(p):
                os.unlink(p)
    
    def test_multiple_conversations(self, temp_db):
        storage = StorageManager(temp_db)
        for i in range(10):
            storage.add_conversation(f"Question {i}", f"Answer {i}")
        stats = storage.get_stats()
        assert stats['total_conversations'] == 10
    
    def test_unicode_content(self, temp_db):
        storage = StorageManager(temp_db)
        conv_id = storage.add_conversation("日本語テスト 🎉", "Unicode response")
        assert conv_id is not None
    
    def test_large_content(self, temp_db):
        storage = StorageManager(temp_db)
        large_text = "x" * 100000
        conv_id = storage.add_conversation(large_text, "Response")
        assert conv_id is not None
    
    def test_concurrent_writes(self, temp_db):
        storage = StorageManager(temp_db)
        errors = []
        
        def writer(i):
            try:
                storage.add_conversation(f"Prompt {i}", f"Response {i}")
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=writer, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        stats = storage.get_stats()
        assert stats['total_conversations'] == 20
    
    def test_close(self, temp_db):
        storage = StorageManager(temp_db)
        storage.close()
        assert len(storage.pool._pool) == 0


class TestConnectionPoolStress:
    """Stress tests for connection pool."""
    
    @pytest.fixture
    def temp_db(self):
        fd, path = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        yield path
        for suffix in ['', '-wal', '-shm']:
            p = path + suffix
            if os.path.exists(p):
                os.unlink(p)
    
    def test_rapid_connections(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=5)
        for _ in range(100):
            with pool.get_connection() as conn:
                conn.execute("SELECT 1")
        pool.close_all()
    
    def test_parallel_reads(self, temp_db):
        pool = ConnectionPool(temp_db, pool_size=5)
        with pool.get_connection() as conn:
            conn.execute("CREATE TABLE test (id INTEGER)")
            for i in range(100):
                conn.execute(f"INSERT INTO test VALUES ({i})")
        
        results = []
        def reader():
            with pool.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM test")
                results.append(cursor.fetchone()[0])
        
        threads = [threading.Thread(target=reader) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert all(r == 100 for r in results)
        pool.close_all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
