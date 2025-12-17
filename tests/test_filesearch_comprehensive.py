"""
Comprehensive tests for jarvis/classes/filesearch.py
Targets: FileSearcher
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestFileSearchImport:
    """Test filesearch module imports."""
    
    def test_filesearch_import(self):
        from jarvis.classes import filesearch
        assert filesearch is not None
    
    def test_file_searcher_import(self):
        from jarvis.classes.filesearch import FileSearcher
        assert FileSearcher is not None


class TestFileSearcherInit:
    """Test FileSearcher initialization."""
    
    def test_init(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        assert fs.search_path is not None


class TestValidateFilename:
    """Test _validate_filename method."""
    
    def test_valid_filename(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_filename("test.txt")
        assert is_valid is True
    
    def test_traversal_attack(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_filename("../etc/passwd")
        assert is_valid is False
        assert "traversal" in error.lower()
    
    def test_absolute_path(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_filename("/etc/passwd")
        assert is_valid is False
    
    def test_null_byte(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_filename("test\0.txt")
        assert is_valid is False
    
    def test_shell_metachar(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_filename("test; rm -rf")
        assert is_valid is False


class TestValidateDirectory:
    """Test _validate_directory method."""
    
    def test_valid_directory(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        is_valid, error = fs._validate_directory(".")
        assert is_valid is True
    
    def test_home_subdir(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        home = os.path.expanduser("~")
        is_valid, error = fs._validate_directory(home)
        assert is_valid is True


class TestSearchByName:
    """Test search_by_name method."""
    
    def test_search_invalid_filename(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        result = fs.search_by_name("../test")
        assert "Invalid" in result
    
    def test_search_valid(self):
        from jarvis.classes.filesearch import FileSearcher
        fs = FileSearcher()
        result = fs.search_by_name("test", ".")
        assert isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
