"""
Extended tests for jarvis/classes/ modules - import verification.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestTasksModule:
    def test_import(self):
        from jarvis.classes.tasks import TaskManager

        assert TaskManager is not None


class TestNotesModule:
    def test_import(self):
        from jarvis.classes.notes import NotesManager

        assert NotesManager is not None


class TestHabitsModule:
    def test_import(self):
        from jarvis.classes.habits import HabitTracker

        assert HabitTracker is not None


class TestClipboardModule:
    def test_import(self):
        from jarvis.classes.clipboard import ClipboardManager

        assert ClipboardManager is not None


class TestAuraModule:
    def test_import(self):
        from jarvis.classes.aura import AURA

        assert AURA is not None


class TestConfigModule:
    def test_import(self):
        from jarvis.classes.config import ConfigManager

        assert ConfigManager is not None


class TestWorkflowModule:
    def test_import(self):
        from jarvis.classes.workflow import WorkflowEngine

        assert WorkflowEngine is not None


class TestSecurityModule:
    def test_import(self):
        from jarvis.classes.security import SecureChannel

        assert SecureChannel is not None


class TestCuriosityModule:
    def test_import(self):
        from jarvis.classes.curiosity import CuriosityEngine

        assert CuriosityEngine is not None


class TestEmailDigestModule:
    def test_import(self):
        from jarvis.classes.emaildigest import EmailDigest

        assert EmailDigest is not None


class TestMemorySearchModule:
    def test_import(self):
        from jarvis.classes.memorysearch import MemorySearch

        assert MemorySearch is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
