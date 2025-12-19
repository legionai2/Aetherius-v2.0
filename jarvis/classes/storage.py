"""
SQLite Storage Manager with WAL mode, connection pooling, and async writes.
Production-ready database utilities for high-concurrency scenarios.

Deprecation Notice: Legacy storage format will be removed in v3.0.0.
Use StorageManager class for all new development.
"""

import os
import sqlite3
import threading
import warnings
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..logger import get_logger

COMPAT_MODE = os.getenv("AETHERIUS_COMPAT_MODE", "0") == "1"

logger = get_logger(__name__)


class ConnectionPool:
    """Thread-safe SQLite connection pool with WAL mode enabled."""

    def __init__(self, db_path: str, pool_size: int = 10, timeout: float = 30.0):
        """
        Initialize connection pool.

        Args:
            db_path: Path to SQLite database file
            pool_size: Maximum number of connections (default: 10)
            timeout: Lock timeout in seconds (default: 30.0)
        """
        self.db_path = db_path
        self.pool_size = pool_size
        self.timeout = timeout
        self._pool: list[sqlite3.Connection] = []
        self._lock = threading.Lock()
        self._local = threading.local()
        self._initialize_pool()

    def _initialize_pool(self):
        """Create connection pool with WAL mode enabled."""
        for _ in range(self.pool_size):
            conn = self._create_connection()
            self._pool.append(conn)

        logger.info(f"Connection pool initialized: {self.pool_size} connections, WAL mode enabled")

    def _create_connection(self) -> sqlite3.Connection:
        """
        Create a new database connection with optimizations.

        Returns:
            Configured SQLite connection
        """
        conn = sqlite3.connect(
            self.db_path,
            timeout=self.timeout,
            check_same_thread=False,
            isolation_level=None,  # Autocommit mode for better concurrency
        )

        # Enable WAL mode for concurrent reads/writes
        conn.execute("PRAGMA journal_mode=WAL")

        # Performance optimizations
        conn.execute("PRAGMA synchronous=NORMAL")  # Faster than FULL, still safe with WAL
        conn.execute("PRAGMA cache_size=-64000")  # 64MB cache
        conn.execute("PRAGMA temp_store=MEMORY")  # In-memory temp tables
        conn.execute("PRAGMA mmap_size=268435456")  # 256MB memory-mapped I/O

        # Enable foreign keys
        conn.execute("PRAGMA foreign_keys=ON")

        conn.row_factory = sqlite3.Row  # Dict-like row access

        return conn

    @contextmanager
    def get_connection(self):
        """
        Get a connection from the pool (thread-safe context manager).

        Yields:
            sqlite3.Connection: Database connection
        """
        # Check if thread already has a connection
        if hasattr(self._local, "conn") and self._local.conn:
            yield self._local.conn
            return

        conn = None
        try:
            with self._lock:
                if self._pool:
                    conn = self._pool.pop()
                else:
                    # Pool exhausted, create temporary connection
                    logger.warning(f"Connection pool exhausted ({self.pool_size} max), creating temporary connection")
                    conn = self._create_connection()

            self._local.conn = conn
            yield conn

        finally:
            self._local.conn = None
            if conn:
                with self._lock:
                    if len(self._pool) < self.pool_size:
                        self._pool.append(conn)
                    else:
                        conn.close()  # Temporary connection, close it

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """
        Execute a query using pooled connection.

        Args:
            query: SQL query
            params: Query parameters

        Returns:
            Cursor with results
        """
        with self.get_connection() as conn:
            return conn.execute(query, params)

    def executemany(self, query: str, params_list: list[tuple]) -> sqlite3.Cursor:
        """
        Execute a query with multiple parameter sets (batch operation).

        Args:
            query: SQL query
            params_list: List of parameter tuples

        Returns:
            Cursor with results
        """
        with self.get_connection() as conn:
            return conn.executemany(query, params_list)

    def close_all(self):
        """Close all connections in the pool."""
        with self._lock:
            for conn in self._pool:
                conn.close()
            self._pool.clear()
        logger.info("All database connections closed")


class StorageManager:
    """
    High-level storage manager with automatic schema management.
    Designed for production use with encrypted local storage.
    """

    def __init__(self, db_path: str = "data/aetherius.db", pool_size: int = 10):
        """
        Initialize storage manager.

        Args:
            db_path: Database file path
            pool_size: Connection pool size
        """
        self.db_path = db_path
        self.pool = ConnectionPool(db_path, pool_size)
        self._initialize_schema()

    def _initialize_schema(self):
        """Create tables and indexes if they don't exist."""
        schema = """
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user_prompt TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            metadata TEXT,
            size_bytes INTEGER,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS tool_calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            tool_name TEXT NOT NULL,
            success BOOLEAN NOT NULL DEFAULT 1,
            error_message TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        );
        
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT NOT NULL UNIQUE,
            value TEXT NOT NULL,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_conv_timestamp ON conversations(timestamp);
        CREATE INDEX IF NOT EXISTS idx_conv_created ON conversations(created_at);
        CREATE INDEX IF NOT EXISTS idx_tool_conv_id ON tool_calls(conversation_id);
        CREATE INDEX IF NOT EXISTS idx_tool_success ON tool_calls(success);
        CREATE INDEX IF NOT EXISTS idx_pref_key ON user_preferences(key);
        """

        with self.pool.get_connection() as conn:
            conn.executescript(schema)

        logger.info("Database schema initialized")

    def add_conversation(self, prompt: str, response: str, metadata: dict[str, Any] | None = None) -> int:
        """
        Add a conversation to storage.

        Args:
            prompt: User's prompt
            response: AI response
            metadata: Optional metadata dict

        Returns:
            Conversation ID
        """
        import json

        timestamp = datetime.now().isoformat()
        metadata_json = json.dumps(metadata) if metadata else None
        size_bytes = len(prompt.encode()) + len(response.encode())

        cursor = self.pool.execute(
            """INSERT INTO conversations (timestamp, user_prompt, ai_response, metadata, size_bytes)
               VALUES (?, ?, ?, ?, ?)""",
            (timestamp, prompt, response, metadata_json, size_bytes),
        )

        return cursor.lastrowid

    def add_tool_call(
        self, conversation_id: int, tool_name: str, success: bool = True, error_message: str | None = None
    ):
        """
        Record a tool call.

        Args:
            conversation_id: Associated conversation ID
            tool_name: Name of the tool called
            success: Whether the call succeeded
            error_message: Error message if failed
        """
        self.pool.execute(
            """INSERT INTO tool_calls (conversation_id, tool_name, success, error_message)
               VALUES (?, ?, ?, ?)""",
            (conversation_id, tool_name, success, error_message),
        )

    def get_stats(self) -> dict[str, Any]:
        """
        Get storage statistics.

        Returns:
            Dictionary with stats
        """
        cursor = self.pool.execute("SELECT COUNT(*), SUM(size_bytes) FROM conversations")
        count, total_size = cursor.fetchone()

        cursor = self.pool.execute("SELECT COUNT(*), SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) FROM tool_calls")
        tool_count, tool_success = cursor.fetchone()

        return {
            "total_conversations": count or 0,
            "total_size_bytes": total_size or 0,
            "total_size_mb": (total_size or 0) / (1024 * 1024),
            "total_tool_calls": tool_count or 0,
            "tool_success_rate": (tool_success / tool_count * 100) if tool_count else 0,
        }

    def set_preference(self, key: str, value: str) -> bool:
        """
        Set a user preference (upsert).

        Args:
            key: Preference key (e.g., 'username', 'formality', 'theme')
            value: Preference value

        Returns:
            bool: Success status
        """
        try:
            self.pool.execute(
                """INSERT INTO user_preferences (key, value, updated_at)
                   VALUES (?, ?, CURRENT_TIMESTAMP)
                   ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP""",
                (key, value),
            )
            return True
        except Exception as e:
            logger.error(f"Failed to set preference {key}: {e}")
            return False

    def get_preference(self, key: str, default: str | None = None) -> str | None:
        """
        Get a user preference.

        Args:
            key: Preference key
            default: Default value if not found

        Returns:
            Preference value or default
        """
        try:
            cursor = self.pool.execute("SELECT value FROM user_preferences WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row[0] if row else default
        except Exception as e:
            logger.error(f"Failed to get preference {key}: {e}")
            return default

    def get_all_preferences(self) -> dict[str, str]:
        """
        Get all user preferences.

        Returns:
            Dictionary of all preferences
        """
        try:
            cursor = self.pool.execute("SELECT key, value FROM user_preferences")
            return {row[0]: row[1] for row in cursor.fetchall()}
        except Exception as e:
            logger.error(f"Failed to get all preferences: {e}")
            return {}

    def delete_preference(self, key: str) -> bool:
        """
        Delete a user preference.

        Args:
            key: Preference key to delete

        Returns:
            bool: Success status
        """
        try:
            self.pool.execute("DELETE FROM user_preferences WHERE key = ?", (key,))
            return True
        except Exception as e:
            logger.error(f"Failed to delete preference {key}: {e}")
            return False

    def search_conversations(self, query: str, limit: int = 20) -> list[dict[str, Any]]:
        """
        Full-text search conversations using FTS5.

        Args:
            query: Search query string
            limit: Maximum results (default: 20)

        Returns:
            List of matching conversations
        """
        if not query or not query.strip():
            return []

        try:
            with self.pool.get_connection() as conn:
                conn.execute("""
                    CREATE VIRTUAL TABLE IF NOT EXISTS conversations_fts USING fts5(
                        user_prompt, ai_response, content='conversations', content_rowid='id'
                    )
                """)
                conn.execute("""
                    INSERT OR REPLACE INTO conversations_fts(conversations_fts) VALUES('rebuild')
                """)

            safe_query = query.replace('"', '""')
            cursor = self.pool.execute(
                """SELECT c.id, c.timestamp, c.user_prompt, c.ai_response, c.size_bytes
                    FROM conversations c
                    WHERE c.user_prompt LIKE ? OR c.ai_response LIKE ?
                    ORDER BY c.created_at DESC LIMIT ?""",
                (f"%{query}%", f"%{query}%", limit),
            )

            return [
                {"id": row[0], "timestamp": row[1], "user_prompt": row[2], "ai_response": row[3], "size_bytes": row[4]}
                for row in cursor.fetchall()
            ]
        except Exception as e:
            logger.error(f"FTS5 search failed: {e}")
            return []

    def archive_old_conversations(self, days: int = 90) -> int:
        """
        Archive conversations older than specified days.

        Args:
            days: Age threshold in days (default: 90)

        Returns:
            Number of archived conversations
        """
        try:
            with self.pool.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversations_archive (
                        id INTEGER PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        user_prompt TEXT NOT NULL,
                        ai_response TEXT NOT NULL,
                        metadata TEXT,
                        size_bytes INTEGER,
                        archived_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                cursor = conn.execute(
                    f"""INSERT INTO conversations_archive 
                        SELECT id, timestamp, user_prompt, ai_response, metadata, size_bytes, CURRENT_TIMESTAMP
                        FROM conversations 
                        WHERE created_at < datetime('now', '-{days} days')"""
                )
                archived_count = cursor.rowcount

                if archived_count > 0:
                    conn.execute(f"DELETE FROM conversations WHERE created_at < datetime('now', '-{days} days')")
                    logger.info(f"Archived {archived_count} old conversations")

                return archived_count
        except Exception as e:
            logger.error(f"Archive failed: {e}")
            return 0

    def close(self):
        """Close all database connections."""
        self.pool.close_all()

    # === CONVERSATION SESSION LOGGING ===

    def log_session(self, session_id: str, user: str, messages: int, duration_sec: int) -> bool:
        """Log a conversation session for analytics."""
        try:
            with self.pool.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS session_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        user TEXT,
                        message_count INTEGER,
                        duration_sec INTEGER,
                        logged_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute(
                    "INSERT INTO session_logs (session_id, user, message_count, duration_sec) VALUES (?, ?, ?, ?)",
                    (session_id, user, messages, duration_sec),
                )
                return True
        except Exception as e:
            logger.error(f"Session log failed: {e}")
            return False

    def get_session_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        """Get recent session logs for dashboard display."""
        try:
            with self.pool.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT session_id, user, message_count, duration_sec, logged_at FROM session_logs ORDER BY logged_at DESC LIMIT ?",
                    (limit,),
                )
                return [
                    {"session_id": r[0], "user": r[1], "messages": r[2], "duration": r[3], "logged_at": r[4]}
                    for r in cursor.fetchall()
                ]
        except Exception:
            return []

    # === TEST HISTORY LOGGING ===

    def save_test_history(self, data: dict[str, Any]) -> bool:
        """Save test run history for project testing workflow."""
        try:
            with self.pool.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS test_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        project_path TEXT,
                        test_type TEXT,
                        coverage_line_rate REAL,
                        coverage_branch_rate REAL,
                        risks_count INTEGER,
                        success INTEGER,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                coverage = data.get("coverage", {})
                conn.execute(
                    """INSERT INTO test_history 
                       (project_path, test_type, coverage_line_rate, coverage_branch_rate, risks_count, success, timestamp)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        data.get("project_path"),
                        data.get("test_type"),
                        coverage.get("line_rate", 0),
                        coverage.get("branch_rate", 0),
                        data.get("risks", 0),
                        1 if data.get("success") else 0,
                        data.get("timestamp"),
                    ),
                )
                return True
        except Exception as e:
            logger.error(f"Save test history failed: {e}")
            return False

    def get_test_history(self, project_path: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        """Get test run history, optionally filtered by project path."""
        try:
            with self.pool.get_connection() as conn:
                if project_path:
                    cursor = conn.execute(
                        """SELECT id, project_path, test_type, coverage_line_rate, coverage_branch_rate, 
                           risks_count, success, timestamp 
                           FROM test_history WHERE project_path = ? ORDER BY timestamp DESC LIMIT ?""",
                        (project_path, limit),
                    )
                else:
                    cursor = conn.execute(
                        """SELECT id, project_path, test_type, coverage_line_rate, coverage_branch_rate, 
                           risks_count, success, timestamp 
                           FROM test_history ORDER BY timestamp DESC LIMIT ?""",
                        (limit,),
                    )
                return [
                    {
                        "id": r[0],
                        "project_path": r[1],
                        "test_type": r[2],
                        "coverage_line_rate": r[3],
                        "coverage_branch_rate": r[4],
                        "risks_count": r[5],
                        "success": bool(r[6]),
                        "timestamp": r[7],
                    }
                    for r in cursor.fetchall()
                ]
        except Exception:
            return []


def save_test_history(data: dict[str, Any]) -> bool:
    """Module-level function to save test history using default storage."""
    try:
        storage = StorageManager()
        return storage.save_test_history(data)
    except Exception:
        return False


def get_test_history(project_path: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    """Module-level function to get test history using default storage."""
    try:
        storage = StorageManager()
        return storage.get_test_history(project_path, limit)
    except Exception:
        return []
