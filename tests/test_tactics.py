"""
Tests for Small Unit Tactics Integration.

Covers: tactics dataset, fine-tuning hooks, RAG tactics, philosophy quotes.
"""

import json
import os
import pytest


class TestTacticsDataset:
    """Test tactics dataset structure and content."""

    def test_dataset_exists(self):
        """Verify tactics dataset file exists."""
        assert os.path.exists("data/tactics_dataset.json")

    def test_dataset_structure(self):
        """Verify dataset has required structure with 50+ entries."""
        with open("data/tactics_dataset.json", 'r') as f:
            data = json.load(f)
        assert "tactics" in data
        assert "metadata" in data
        assert len(data["tactics"]) >= 50

    def test_tactics_have_ooda(self):
        """Verify OODA loop tactics are present."""
        with open("data/tactics_dataset.json", 'r') as f:
            data = json.load(f)
        ooda_tactics = [t for t in data["tactics"] if t.get("category") == "ooda"]
        assert len(ooda_tactics) >= 1


class TestFineTuningHooks:
    """Test fine-tuning with tactics dataset."""

    def test_load_tactics_dataset(self):
        """Verify tactics dataset loads correctly with 50+ entries."""
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        tactics = fl.load_tactics_dataset()
        assert isinstance(tactics, list)
        assert len(tactics) >= 50

    def test_finetune_with_tactics(self):
        """Verify fine-tuning with tactics returns valid response."""
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        result = fl.finetune_with_tactics("llama2")
        assert result["status"] == "queued"
        assert result["samples"] >= 50


class TestTacticalRAG:
    """Test tactical RAG retrieval."""

    def test_rag_tactics_returns_guidance(self):
        """Verify RAG returns tactical guidance for strategy query."""
        from jarvis.classes.notes import NotesManager
        from jarvis.utils import cipher
        nm = NotesManager(cipher)
        result = nm.rag_tactics("How do I debug a complex problem?")
        assert "Tactical RAG" in result or "OODA" in result.lower() or "ooda" in result.lower()

    def test_rag_tactics_handles_missing_data(self):
        """Verify RAG handles missing tactics gracefully."""
        from jarvis.classes.notes import NotesManager
        from jarvis.utils import cipher
        nm = NotesManager(cipher)
        result = nm.rag_tactics("test query", tactics_data=[])
        assert "No tactics" in result or "No tactical" in result


class TestTacticalPhilosophy:
    """Test tactical wisdom in philosophy corner."""

    def test_tactical_quote_exists(self):
        """Verify get_tactical_quote returns a quote."""
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        quote = pc.get_tactical_quote()
        assert "quote" in quote
        assert len(quote["quote"]) > 10

    def test_tactical_quote_theme(self):
        """Verify tactical quotes have tactics theme."""
        from jarvis.classes.philosophy import PhilosophyCorner
        pc = PhilosophyCorner()
        quote = pc.get_tactical_quote()
        assert quote.get("theme") == "tactics"


class TestTacticsShortcut:
    """Test tactics command shortcut."""

    def test_tactics_shortcut(self):
        """Verify 'tactics' shortcut returns tactical wisdom."""
        from jarvis.classes.shortcuts import handle_shortcut
        result = handle_shortcut("tactics")
        assert result is not None
        assert "🎯" in result or "OODA" in result
