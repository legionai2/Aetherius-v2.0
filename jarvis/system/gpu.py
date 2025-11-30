"""
GPU Detection - Hardware acceleration support for Aetherius v2.0.
Provides safe GPU detection with CPU fallback.
"""

import os
from typing import Tuple, Optional
from ..logger import get_logger

logger = get_logger(__name__)

_device_cache: Optional[str] = None


def get_compute_device() -> str:
    """
    Detect available compute device (CUDA GPU or CPU).
    Returns cached result for efficiency.
    
    Returns:
        str: 'cuda', 'mps' (Apple Silicon), or 'cpu'
    """
    global _device_cache
    
    if _device_cache is not None:
        return _device_cache
    
    device = "cpu"
    
    try:
        import torch
        if torch.cuda.is_available():
            device = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
            logger.info(f"[GPU] CUDA available: {gpu_name}")
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            device = "mps"
            logger.info("[GPU] Apple Metal (MPS) available")
        else:
            logger.info("[GPU] No GPU available, using CPU")
    except ImportError:
        logger.debug("[GPU] PyTorch not installed, using CPU")
    except Exception as e:
        logger.warning(f"[GPU] Detection failed: {e}, using CPU")
    
    _device_cache = device
    return device


def is_gpu_available() -> bool:
    """Check if GPU acceleration is available."""
    return get_compute_device() != "cpu"


def get_gpu_info() -> dict:
    """
    Get detailed GPU information if available.
    
    Returns:
        dict: GPU info including name, memory, device type
    """
    info = {
        "device": get_compute_device(),
        "available": is_gpu_available(),
        "name": None,
        "memory_gb": None,
    }
    
    if not is_gpu_available():
        return info
    
    try:
        import torch
        if info["device"] == "cuda":
            info["name"] = torch.cuda.get_device_name(0)
            info["memory_gb"] = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    except Exception:
        pass
    
    return info


def get_optimal_workers() -> int:
    """
    Get optimal number of workers based on hardware.
    
    Returns:
        int: Recommended number of parallel workers
    """
    import os
    cpu_count = os.cpu_count() or 4
    
    if is_gpu_available():
        return min(cpu_count, 8)
    return min(cpu_count, 4)
