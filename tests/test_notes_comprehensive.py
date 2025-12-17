"""
Comprehensive tests for jarvis/classes/notes.py
Targets: NotesManager
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock
from cryptography.fernet import Fernet


class TestNotesImport:
    """Test notes module imports."""
    
    def test_notes_import(self):
        from jarvis.classes import notes
        assert notes is not None
    
    def test_notes_manager_import(self):
        from jarvis.classes.notes import NotesManager
        assert NotesManager is not None


class TestNotesManagerInit:
    """Test NotesManager initialization."""
    
    def test_init(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            nm = NotesManager(cipher)
            assert nm.notes == []
            assert nm.next_id == 1


class TestAddNote:
    """Test add_note method."""
    
    def test_add_note(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            with patch.object(NotesManager, '_save_notes'):
                nm = NotesManager(cipher)
                result = nm.add_note("Test note")
                assert "saved" in result.lower()
                assert len(nm.notes) == 1
    
    def test_add_note_with_tags(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            with patch.object(NotesManager, '_save_notes'):
                nm = NotesManager(cipher)
                result = nm.add_note("Test note", tags=["work", "urgent"])
                assert "work" in result


class TestSearchNotes:
    """Test search_notes method."""
    
    def test_search_no_results(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            nm = NotesManager(cipher)
            result = nm.search_notes("nonexistent")
            assert "No notes found" in result
    
    def test_search_with_results(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            with patch.object(NotesManager, '_save_notes'):
                nm = NotesManager(cipher)
                nm.add_note("Test content")
                result = nm.search_notes("Test")
                assert "Found" in result


class TestListNotes:
    """Test list_notes method."""
    
    def test_list_empty(self):
        from jarvis.classes.notes import NotesManager
        key = Fernet.generate_key()
        cipher = Fernet(key)
        
        with patch('jarvis.classes.notes.os.path.exists', return_value=False):
            nm = NotesManager(cipher)
            result = nm.list_notes()
            assert isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
