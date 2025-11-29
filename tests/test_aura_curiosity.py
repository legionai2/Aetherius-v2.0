"""
Tests for AURA/Curiosity Stability Enhancements.
Covers: Chain testing, confidence guards, fine-tuning hooks.
"""

import pytest


class TestAURAChains:
    """Tests for AURA multi-step chain execution."""
    
    def test_chain_success(self):
        """Test successful chain execution."""
        from jarvis.classes.aura import AURA
        aura = AURA(persist=False)
        
        steps = [
            {"action": "add_context", "params": {"input": "test"}},
            {"action": "get_insight", "params": {}},
        ]
        result = aura.run_chain(steps, mock_mode=True)
        
        assert result["success"] is True
        assert len(result["steps"]) == 2
        assert all(s["status"] == "ok" for s in result["steps"])
    
    def test_chain_recovery(self):
        """Test chain error recovery."""
        from jarvis.classes.aura import AURA
        aura = AURA(persist=False)
        
        steps = [
            {"action": "unknown_action", "params": {}},
        ]
        result = aura.run_chain(steps, mock_mode=True)
        
        assert len(result["steps"]) == 1
        assert "Mock executed" in result["steps"][0]["result"]
    
    def test_mock_step_execution(self):
        """Test mock step returns expected results."""
        from jarvis.classes.aura import AURA
        aura = AURA(persist=False)
        
        result = aura._mock_step("set_preference", {"key": "theme"})
        assert "Preference set" in result


class TestCuriosityGuards:
    """Tests for curiosity confidence thresholds."""
    
    def test_confidence_calculation_high(self):
        """Test high confidence for philosophical content."""
        from jarvis.classes.curiosity import CuriosityEngine
        engine = CuriosityEngine()
        
        response = "💭 What if Marcus Aurelius ran a VPN? Stoic wisdom meets encryption."
        confidence = engine.calculate_confidence(response)
        
        assert confidence >= 0.6
    
    def test_confidence_calculation_low(self):
        """Test low confidence for short content."""
        from jarvis.classes.curiosity import CuriosityEngine
        engine = CuriosityEngine()
        
        response = "Hi"
        confidence = engine.calculate_confidence(response)
        
        assert confidence <= 0.3
    
    def test_guarded_spark_returns_content(self):
        """Test guarded spark returns valid content."""
        from jarvis.classes.curiosity import CuriosityEngine
        engine = CuriosityEngine()
        
        result = engine.guarded_spark(threshold=0.3)
        
        assert len(result) > 10
        assert "Confidence:" in result or "Uncertain" in result


class TestFineTuningHooks:
    """Tests for Ollama fine-tuning hooks."""
    
    def test_finetune_with_data(self):
        """Test fine-tune job queuing."""
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        
        data = [
            {"prompt": "What is Stoicism?", "response": "A philosophy..."},
            {"prompt": "Who was Marcus?", "response": "An emperor..."},
        ]
        result = fl.ollama_finetune("llama2", data)
        
        assert result["status"] == "queued"
        assert result["samples"] == 2
        assert result["zero_trust"] is True
    
    def test_finetune_empty_data(self):
        """Test fine-tune with empty data."""
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        
        result = fl.ollama_finetune("llama2", [])
        
        assert result["status"] == "error"
    
    def test_finetune_status(self):
        """Test fine-tune status retrieval."""
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        
        status = fl.get_finetune_status()
        
        assert "active_jobs" in status
        assert "privacy_budget_remaining" in status


class TestDashboardFinetune:
    """Tests for dashboard fine-tune UI hook."""
    
    def test_finetune_form_empty(self):
        """Test finetune form with no samples."""
        from jarvis.classes.dashboard import Dashboard
        dash = Dashboard(None, None, None, None)
        
        result = dash.finetune_form("llama2", [])
        
        assert "Fine-tune" in result or "error" in result
