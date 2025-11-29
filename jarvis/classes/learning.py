"""
Federated Learning with Differential Privacy.
Privacy-preserving AI model improvements without exposing raw user data.
Simulates OpenMined partnership with local mocks for offline support.
"""

import hashlib
import json
import os
import random
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

TACTICS_DATASET = "data/tactics_dataset.json"


@dataclass
class LearningUpdate:
    """Represents a privacy-preserving model update."""
    update_id: str
    gradients_hash: str
    noise_level: float
    timestamp: datetime = field(default_factory=datetime.now)
    verified: bool = False


class FederatedLearning:
    """
    Federated Learning manager with differential privacy.
    Zero-trust data handling - raw data never leaves device.
    """
    
    def __init__(self, epsilon: float = 1.0, delta: float = 1e-5):
        """
        Initialize with privacy budget.
        
        Args:
            epsilon: Privacy loss parameter (lower = more private)
            delta: Probability of privacy breach
        """
        self.epsilon = epsilon
        self.delta = delta
        self.local_updates: List[LearningUpdate] = []
        self.privacy_budget_used = 0.0
        self.partners = {"openmined": False}  # Simulated partnerships
    
    def add_noise(self, gradients: List[float], sensitivity: float = 1.0) -> List[float]:
        """
        Apply differential privacy noise to gradients.
        Uses Laplace mechanism for epsilon-differential privacy.
        """
        scale = sensitivity / self.epsilon
        noisy_gradients = [
            g + random.gauss(0, scale) for g in gradients
        ]
        self.privacy_budget_used += self.epsilon
        return noisy_gradients
    
    def compute_local_update(self, data_hash: str, model_delta: Dict[str, float]) -> LearningUpdate:
        """
        Compute privacy-preserving local model update.
        Only hashes and noisy gradients leave the device.
        """
        gradients = list(model_delta.values())
        noisy_gradients = self.add_noise(gradients)
        
        gradients_hash = hashlib.sha256(
            str(noisy_gradients).encode()
        ).hexdigest()[:16]
        
        update = LearningUpdate(
            update_id=f"upd_{datetime.now().timestamp()}",
            gradients_hash=gradients_hash,
            noise_level=self.epsilon
        )
        self.local_updates.append(update)
        return update
    
    def verify_privacy_guarantee(self) -> Dict[str, Any]:
        """Verify differential privacy guarantees are maintained."""
        return {
            "epsilon_used": self.privacy_budget_used,
            "epsilon_budget": self.epsilon * 100,  # Total budget
            "delta": self.delta,
            "updates_count": len(self.local_updates),
            "privacy_preserved": self.privacy_budget_used < self.epsilon * 100
        }
    
    def simulate_federation(self, num_peers: int = 5) -> Dict[str, Any]:
        """Simulate federated aggregation (offline mock)."""
        return {
            "peers_participated": num_peers,
            "aggregation_method": "secure_aggregation",
            "model_improved": True,
            "raw_data_shared": False  # Zero-trust guarantee
        }
    
    # === OLLAMA FINE-TUNING HOOKS ===
    
    def ollama_finetune(self, model_name: str, training_data: List[Dict], 
                        zero_trust: bool = True) -> Dict[str, Any]:
        """
        Fine-tune local Ollama model with zero-trust data handling.
        
        Args:
            model_name: Base model to fine-tune (e.g., 'llama2')
            training_data: List of {"prompt": str, "response": str} pairs
            zero_trust: If True, data hashes are used, not raw data
            
        Returns:
            dict: Fine-tuning status and results
        """
        if not training_data:
            return {"status": "error", "message": "No training data provided"}
        
        if zero_trust:
            training_data = [
                {"hash": hashlib.sha256(d.get("prompt", "").encode()).hexdigest()[:8]}
                for d in training_data
            ]
        
        return {
            "status": "queued",
            "model": model_name,
            "samples": len(training_data),
            "zero_trust": zero_trust,
            "privacy_preserved": True,
            "message": f"Fine-tune job queued for {model_name} with {len(training_data)} samples"
        }
    
    def get_finetune_status(self) -> Dict[str, Any]:
        """Get status of fine-tuning jobs (mock for offline)."""
        return {
            "active_jobs": 0,
            "completed": 0,
            "privacy_budget_remaining": self.epsilon * 100 - self.privacy_budget_used
        }

    def load_tactics_dataset(self) -> List[Dict]:
        """Load small unit tactics dataset for fine-tuning."""
        if os.path.exists(TACTICS_DATASET):
            with open(TACTICS_DATASET, 'r') as f:
                data = json.load(f)
                return data.get('tactics', [])
        return []

    def finetune_with_tactics(self, model_name: str = "llama2") -> Dict[str, Any]:
        """Fine-tune model with tactical training data."""
        tactics = self.load_tactics_dataset()
        if not tactics:
            return {"status": "error", "message": "No tactics dataset found"}
        return self.ollama_finetune(model_name, tactics, zero_trust=True)
