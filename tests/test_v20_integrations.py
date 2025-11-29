"""
Tests for v2.0 Integrations.
Covers: RAG Notes, Fine-Tuning UI, Datasette-like Queries.
"""

import pytest
from unittest.mock import MagicMock


class TestRAGNotes:
    """Tests for RAG (Retrieval-Augmented Generation) on notes."""
    
    def test_rag_empty_notes(self):
        """Test RAG with no notes."""
        from jarvis.classes.notes import NotesManager
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        notes = NotesManager(cipher)
        notes.notes = []
        
        result = notes.rag_notes("test query")
        
        assert "No notes available" in result
    
    def test_rag_offline_mode(self):
        """Test RAG offline returns context."""
        from jarvis.classes.notes import NotesManager
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        notes = NotesManager(cipher)
        notes.notes = [
            {"id": 1, "content": "Python programming tips", "created": "2025-01-01"},
            {"id": 2, "content": "JavaScript best practices", "created": "2025-01-02"},
        ]
        
        result = notes.rag_notes("programming tips")
        
        assert "RAG Context" in result or "Python" in result
    
    def test_rag_with_ollama(self):
        """Test RAG with mocked Ollama function."""
        from jarvis.classes.notes import NotesManager
        from cryptography.fernet import Fernet
        
        cipher = Fernet(Fernet.generate_key())
        notes = NotesManager(cipher)
        notes.notes = [{"id": 1, "content": "Test note", "created": "2025-01-01"}]
        
        mock_ollama = MagicMock(return_value="Generated answer from Ollama")
        result = notes.rag_notes("test", ollama_func=mock_ollama)
        
        assert mock_ollama.called or "RAG Context" in result


class TestFineTuningUI:
    """Tests for fine-tuning dashboard UI."""
    
    def test_finetune_panel(self):
        """Test fine-tuning status panel."""
        from jarvis.classes.dashboard import Dashboard
        dash = Dashboard(None, None, None, None)
        
        result = dash.get_finetune_panel()
        
        assert "Fine-tune" in result or "Jobs" in result
    
    def test_finetune_logging(self):
        """Test fine-tuning metrics logging."""
        from jarvis.classes.dashboard import Dashboard
        dash = Dashboard(None, None, None, None)
        
        result = dash.finetune_form("llama2", [{"prompt": "test"}])
        
        assert "Fine-tune" in result


class TestDatasetteQueries:
    """Tests for Datasette-like DB queries."""
    
    def test_query_valid_table(self):
        """Test query with valid table."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db("tasks")
        
        assert "SELECT * FROM tasks" in result
    
    def test_query_with_where(self):
        """Test query with WHERE clause."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db('tasks WHERE priority="high"')
        
        assert "WHERE" in result
        assert "priority" in result
    
    def test_query_invalid_table(self):
        """Test query with invalid table."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db("users")
        
        assert "not allowed" in result
    
    def test_query_sql_injection(self):
        """Test query blocks SQL injection."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db("tasks WHERE 1=1; DROP TABLE tasks")
        
        assert "Invalid WHERE" in result
    
    def test_query_blocks_union(self):
        """Test query blocks UNION attacks."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db('tasks WHERE id=1 UNION SELECT * FROM users')
        
        assert "Invalid WHERE" in result
    
    def test_query_blocks_or(self):
        """Test query blocks OR conditions."""
        from jarvis.classes.shell_handler import AetherShell
        shell = AetherShell()
        
        result = shell.query_db('tasks WHERE priority="high" OR 1=1')
        
        assert "Invalid WHERE" in result
