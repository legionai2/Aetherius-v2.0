"""
Comprehensive tests for jarvis/classes/knowledge.py
Targets: KnowledgeManager, KnowledgeBlock
"""

import pytest
import sys
import os
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestKnowledgeImport:
    """Test knowledge module imports."""
    
    def test_knowledge_import(self):
        from jarvis.classes import knowledge
        assert knowledge is not None
    
    def test_knowledge_manager_import(self):
        from jarvis.classes.knowledge import KnowledgeManager
        assert KnowledgeManager is not None
    
    def test_knowledge_block_import(self):
        from jarvis.classes.knowledge import KnowledgeBlock
        assert KnowledgeBlock is not None


class TestKnowledgeBlock:
    """Test KnowledgeBlock dataclass."""
    
    def test_create_block(self):
        from jarvis.classes.knowledge import KnowledgeBlock
        block = KnowledgeBlock(
            block_id="kb_1",
            title="Test",
            content="Content",
            tags=["test"],
            links=[],
            created="2025-01-01"
        )
        assert block.block_id == "kb_1"
        assert block.block_type == "note"


class TestKnowledgeManagerInit:
    """Test KnowledgeManager initialization."""
    
    def test_init(self):
        from jarvis.classes.knowledge import KnowledgeManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_kb.db")
            km = KnowledgeManager(db_path=db_path)
            assert km.db_path == db_path


class TestAddBlock:
    """Test add_block method."""
    
    def test_add_block(self):
        from jarvis.classes.knowledge import KnowledgeManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_kb.db")
            km = KnowledgeManager(db_path=db_path)
            block_id = km.add_block("Test Title", "Test Content")
            assert block_id.startswith("kb_")


class TestGetBlock:
    """Test get_block method."""
    
    def test_get_block(self):
        from jarvis.classes.knowledge import KnowledgeManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_kb.db")
            km = KnowledgeManager(db_path=db_path)
            block_id = km.add_block("Test", "Content", tags=["tag1"])
            block = km.get_block(block_id)
            assert block is not None
            assert block.title == "Test"
    
    def test_get_nonexistent_block(self):
        from jarvis.classes.knowledge import KnowledgeManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_kb.db")
            km = KnowledgeManager(db_path=db_path)
            block = km.get_block("nonexistent")
            assert block is None


class TestKnowledgeBlockSearch:
    """Test knowledge_block search method."""
    
    def test_search_knowledge(self):
        from jarvis.classes.knowledge import KnowledgeManager
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_kb.db")
            km = KnowledgeManager(db_path=db_path)
            km.add_block("Python Tips", "Use list comprehensions")
            results = km.knowledge_block("Python")
            assert isinstance(results, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
