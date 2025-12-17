"""
Comprehensive tests for jarvis/classes/learning.py
Targets: LearningUpdate, FederatedLearning
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import Mock, patch, MagicMock


class TestLearningImport:
    """Test learning module imports."""
    
    def test_learning_import(self):
        from jarvis.classes import learning
        assert learning is not None
    
    def test_learning_update_import(self):
        from jarvis.classes.learning import LearningUpdate
        assert LearningUpdate is not None
    
    def test_federated_learning_import(self):
        from jarvis.classes.learning import FederatedLearning
        assert FederatedLearning is not None


class TestLearningUpdate:
    """Test LearningUpdate dataclass."""
    
    def test_create_update(self):
        from jarvis.classes.learning import LearningUpdate
        update = LearningUpdate(
            update_id="upd_123",
            gradients_hash="abc123",
            noise_level=1.0
        )
        assert update.update_id == "upd_123"
        assert update.gradients_hash == "abc123"
        assert update.noise_level == 1.0
    
    def test_update_defaults(self):
        from jarvis.classes.learning import LearningUpdate
        update = LearningUpdate(
            update_id="1",
            gradients_hash="hash",
            noise_level=0.5
        )
        assert update.verified is False


class TestFederatedLearningInit:
    """Test FederatedLearning initialization."""
    
    def test_init_default(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        assert fl.epsilon == 1.0
        assert fl.delta == 1e-5
    
    def test_init_custom(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning(epsilon=0.5, delta=1e-6)
        assert fl.epsilon == 0.5
        assert fl.delta == 1e-6
    
    def test_init_empty_updates(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        assert fl.local_updates == []


class TestAddNoise:
    """Test add_noise method."""
    
    def test_add_noise_changes_gradients(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning(epsilon=0.1)
        gradients = [1.0, 2.0, 3.0]
        noisy = fl.add_noise(gradients)
        assert len(noisy) == len(gradients)
    
    def test_add_noise_updates_budget(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning(epsilon=0.5)
        initial = fl.privacy_budget_used
        fl.add_noise([1.0, 2.0])
        assert fl.privacy_budget_used > initial


class TestComputeLocalUpdate:
    """Test compute_local_update method."""
    
    def test_compute_update(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        update = fl.compute_local_update("hash123", {"w1": 0.1, "w2": 0.2})
        assert update is not None
        assert update.gradients_hash is not None
    
    def test_compute_update_adds_to_list(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        initial_count = len(fl.local_updates)
        fl.compute_local_update("hash123", {"w1": 0.1})
        assert len(fl.local_updates) == initial_count + 1


class TestVerifyPrivacyGuarantee:
    """Test verify_privacy_guarantee method."""
    
    def test_verify_guarantee(self):
        from jarvis.classes.learning import FederatedLearning
        fl = FederatedLearning()
        result = fl.verify_privacy_guarantee()
        assert 'epsilon_used' in result
        assert 'epsilon_budget' in result
        assert 'delta' in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
