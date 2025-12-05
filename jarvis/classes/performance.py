"""
Performance Optimizations - Resource efficiency for Aetherius v2.0

Provides:
- Quantization options (MXFP4, GGUF via Ollama, INT8, FP16)
- Enhanced GPU/CPU detection with memory management
- Large model support (20B+ params) with interrupts
- Optimized multiprocessing for batch operations
- Device-agnostic encoding
"""

import os
import gc
import threading
import time
from typing import Dict, Any, Optional, List, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..logger import get_logger, safe_execute

logger = get_logger(__name__)


class QuantizationType(Enum):
    """Supported quantization types."""
    FP32 = "fp32"
    FP16 = "fp16"
    INT8 = "int8"
    INT4 = "int4"
    MXFP4 = "mxfp4"
    GGUF_Q4 = "gguf_q4"
    GGUF_Q5 = "gguf_q5"
    GGUF_Q8 = "gguf_q8"


@dataclass
class DeviceCapabilities:
    """Hardware capability information."""
    device_type: str = "cpu"
    device_name: str = "Unknown"
    memory_gb: float = 0.0
    compute_capability: Optional[Tuple[int, int]] = None
    supports_fp16: bool = False
    supports_int8: bool = False
    optimal_batch_size: int = 1
    max_model_size_gb: float = 0.0


@dataclass  
class ModelConfig:
    """Configuration for model loading with quantization."""
    model_name: str
    quantization: QuantizationType = QuantizationType.FP16
    max_memory_gb: float = 8.0
    offload_to_cpu: bool = False
    use_flash_attention: bool = True
    device_map: str = "auto"


class HardwareProfiler:
    """
    Enhanced hardware profiler with memory management.
    Detects optimal settings for the current hardware.
    """
    
    def __init__(self):
        self._capabilities: Optional[DeviceCapabilities] = None
        self._lock = threading.RLock()
        self._memory_threshold = float(os.getenv("AETHERIUS_MEMORY_THRESHOLD", "0.8"))
    
    def get_capabilities(self, refresh: bool = False) -> DeviceCapabilities:
        """Get hardware capabilities (cached unless refresh=True)."""
        with self._lock:
            if self._capabilities is None or refresh:
                self._capabilities = self._detect_capabilities()
            return self._capabilities
    
    def _detect_capabilities(self) -> DeviceCapabilities:
        """Detect all hardware capabilities."""
        caps = DeviceCapabilities()
        
        try:
            import torch
            
            if torch.cuda.is_available():
                caps.device_type = "cuda"
                caps.device_name = torch.cuda.get_device_name(0)
                props = torch.cuda.get_device_properties(0)
                caps.memory_gb = props.total_memory / (1024**3)
                caps.compute_capability = (props.major, props.minor)
                caps.supports_fp16 = props.major >= 7
                caps.supports_int8 = props.major >= 7
                caps.optimal_batch_size = self._compute_optimal_batch(caps.memory_gb)
                caps.max_model_size_gb = caps.memory_gb * 0.85
                logger.info(f"[PERF] CUDA detected: {caps.device_name}, {caps.memory_gb:.1f}GB")
                
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                caps.device_type = "mps"
                caps.device_name = "Apple Silicon (MPS)"
                caps.memory_gb = self._get_system_memory() * 0.75
                caps.supports_fp16 = True
                caps.supports_int8 = True
                caps.optimal_batch_size = 4
                caps.max_model_size_gb = caps.memory_gb * 0.5
                logger.info(f"[PERF] MPS detected: {caps.memory_gb:.1f}GB available")
                
            else:
                caps = self._cpu_fallback()
                
        except ImportError:
            caps = self._cpu_fallback()
        except Exception as e:
            logger.warning(f"[PERF] Detection error: {e}")
            caps = self._cpu_fallback()
        
        return caps
    
    def _cpu_fallback(self) -> DeviceCapabilities:
        """Create CPU-only capabilities."""
        mem = self._get_system_memory()
        return DeviceCapabilities(
            device_type="cpu",
            device_name=f"CPU ({os.cpu_count() or 1} cores)",
            memory_gb=mem,
            supports_fp16=False,
            supports_int8=True,
            optimal_batch_size=min(os.cpu_count() or 1, 4),
            max_model_size_gb=mem * 0.5
        )
    
    def _get_system_memory(self) -> float:
        """Get available system memory in GB."""
        try:
            import psutil
            return psutil.virtual_memory().available / (1024**3)
        except ImportError:
            return 8.0
    
    def _compute_optimal_batch(self, vram_gb: float) -> int:
        """Compute optimal batch size based on VRAM."""
        if vram_gb >= 24:
            return 32
        elif vram_gb >= 16:
            return 16
        elif vram_gb >= 8:
            return 8
        elif vram_gb >= 4:
            return 4
        return 1
    
    def get_recommended_quantization(self, model_size_gb: float) -> QuantizationType:
        """Recommend quantization based on hardware and model size."""
        caps = self.get_capabilities()
        
        if model_size_gb <= caps.max_model_size_gb:
            if caps.supports_fp16:
                return QuantizationType.FP16
            return QuantizationType.FP32
        
        if caps.device_type == "cuda" and caps.supports_int8:
            if model_size_gb <= caps.max_model_size_gb * 2:
                return QuantizationType.INT8
        
        if model_size_gb <= caps.max_model_size_gb * 4:
            return QuantizationType.INT4
        
        return QuantizationType.GGUF_Q4
    
    def check_memory_pressure(self) -> float:
        """Check current memory usage as fraction (0-1)."""
        try:
            import psutil
            return psutil.virtual_memory().percent / 100
        except ImportError:
            return 0.5
    
    def is_memory_critical(self) -> bool:
        """Check if memory usage is above threshold."""
        return self.check_memory_pressure() > self._memory_threshold
    
    def trigger_gc(self):
        """Trigger garbage collection to free memory."""
        gc.collect()
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except ImportError:
            pass


class OllamaQuantizationManager:
    """
    Manage Ollama model quantization options.
    
    Supports GGUF quantization levels for edge devices:
    - Q4_0, Q4_K_M: Smallest, fastest
    - Q5_0, Q5_K_M: Balanced
    - Q8_0: Highest quality
    """
    
    QUANTIZATION_MAP = {
        QuantizationType.GGUF_Q4: ":q4_0",
        QuantizationType.GGUF_Q5: ":q5_0", 
        QuantizationType.GGUF_Q8: ":q8_0",
    }
    
    LARGE_MODELS = {
        "llama3:70b": 40.0,
        "mixtral:8x7b": 26.0,
        "qwen:32b": 20.0,
        "deepseek:33b": 22.0,
        "codellama:34b": 21.0,
        "llama3:8b": 4.7,
        "mistral:7b": 4.1,
        "gemma:7b": 4.5,
        "phi3:14b": 8.0,
    }
    
    def __init__(self):
        self._profiler = HardwareProfiler()
        self._running_models: Dict[str, threading.Thread] = {}
        self._interrupt_flags: Dict[str, threading.Event] = {}
    
    def get_model_size(self, model_name: str) -> float:
        """Get estimated model size in GB."""
        base_name = model_name.split(':')[0]
        for known, size in self.LARGE_MODELS.items():
            if known.startswith(base_name):
                return size
        return 4.0
    
    def select_quantization(self, model_name: str) -> str:
        """Select optimal quantization for model based on hardware."""
        caps = self._profiler.get_capabilities()
        model_size = self.get_model_size(model_name)
        
        if model_size <= caps.max_model_size_gb:
            return model_name
        
        if model_size <= caps.max_model_size_gb * 2:
            suffix = self.QUANTIZATION_MAP.get(QuantizationType.GGUF_Q8, "")
            logger.info(f"[QUANT] Using Q8 for {model_name}")
            return f"{model_name.split(':')[0]}{suffix}"
        
        if model_size <= caps.max_model_size_gb * 4:
            suffix = self.QUANTIZATION_MAP.get(QuantizationType.GGUF_Q5, "")
            logger.info(f"[QUANT] Using Q5 for {model_name}")
            return f"{model_name.split(':')[0]}{suffix}"
        
        suffix = self.QUANTIZATION_MAP.get(QuantizationType.GGUF_Q4, "")
        logger.info(f"[QUANT] Using Q4 for large model {model_name}")
        return f"{model_name.split(':')[0]}{suffix}"
    
    def can_run_model(self, model_name: str) -> Tuple[bool, str]:
        """Check if model can run on current hardware."""
        caps = self._profiler.get_capabilities()
        model_size = self.get_model_size(model_name)
        
        min_required = model_size / 8
        
        if caps.memory_gb < min_required:
            return False, f"Need {min_required:.1f}GB, have {caps.memory_gb:.1f}GB"
        
        if model_size > caps.max_model_size_gb:
            quant = self.select_quantization(model_name)
            return True, f"Will use quantized: {quant}"
        
        return True, "Full precision available"
    
    def interrupt_model(self, model_id: str) -> bool:
        """Send interrupt signal to running model."""
        if model_id in self._interrupt_flags:
            self._interrupt_flags[model_id].set()
            logger.info(f"[INTERRUPT] Signaled {model_id}")
            return True
        return False
    
    def is_interrupted(self, model_id: str) -> bool:
        """Check if model has been interrupted."""
        if model_id in self._interrupt_flags:
            return self._interrupt_flags[model_id].is_set()
        return False
    
    def create_interrupt_token(self, model_id: str) -> threading.Event:
        """Create interrupt token for a model run."""
        event = threading.Event()
        self._interrupt_flags[model_id] = event
        return event
    
    def clear_interrupt(self, model_id: str):
        """Clear interrupt flag for model."""
        if model_id in self._interrupt_flags:
            del self._interrupt_flags[model_id]


class BatchProcessor:
    """
    Optimized batch processor for CPU-bound operations.
    
    Features:
    - Adaptive chunking based on hardware
    - Memory-aware processing
    - Interrupt support for long operations
    """
    
    def __init__(self):
        self._profiler = HardwareProfiler()
        self._interrupt = threading.Event()
    
    def get_optimal_chunk_size(self, total_items: int) -> int:
        """Calculate optimal chunk size based on hardware."""
        caps = self._profiler.get_capabilities()
        
        base_chunk = caps.optimal_batch_size * 10
        
        if total_items <= base_chunk:
            return total_items
        
        if self._profiler.is_memory_critical():
            return max(1, base_chunk // 2)
        
        return min(base_chunk, total_items // (os.cpu_count() or 1))
    
    def process_batch(self, items: List[Any], processor: Callable,
                      chunk_size: Optional[int] = None,
                      progress_callback: Optional[Callable] = None) -> List[Any]:
        """
        Process items in optimized batches.
        
        Args:
            items: Items to process
            processor: Function to apply to each item
            chunk_size: Optional override for chunk size
            progress_callback: Optional callback(processed, total)
            
        Returns:
            List of processed results
        """
        if not items:
            return []
        
        self._interrupt.clear()
        chunk_size = chunk_size or self.get_optimal_chunk_size(len(items))
        
        results = []
        total = len(items)
        
        for i in range(0, total, chunk_size):
            if self._interrupt.is_set():
                logger.info(f"[BATCH] Interrupted at {len(results)}/{total}")
                break
            
            chunk = items[i:i + chunk_size]
            
            if self._profiler.is_memory_critical():
                self._profiler.trigger_gc()
            
            try:
                chunk_results = [processor(item) for item in chunk]
                results.extend(chunk_results)
            except Exception as e:
                logger.error(f"[BATCH] Chunk error: {e}")
                results.extend([None] * len(chunk))
            
            if progress_callback:
                progress_callback(len(results), total)
        
        return results
    
    def process_parallel(self, items: List[Any], processor: Callable,
                         max_workers: Optional[int] = None) -> List[Any]:
        """
        Process items in parallel using multiprocessing.
        Falls back to sequential on error.
        """
        from .cpu_pool import map_in_processes, PoolError
        
        if not items:
            return []
        
        caps = self._profiler.get_capabilities()
        max_workers = max_workers or caps.optimal_batch_size
        
        try:
            return map_in_processes(processor, items)
        except PoolError:
            logger.warning("[BATCH] Parallel failed, using sequential")
            return [processor(item) for item in items]
        except Exception as e:
            logger.error(f"[BATCH] Error: {e}")
            return [processor(item) for item in items]
    
    def interrupt(self):
        """Signal interrupt for batch processing."""
        self._interrupt.set()
    
    def is_interrupted(self) -> bool:
        """Check if processing was interrupted."""
        return self._interrupt.is_set()


class EncodingManager:
    """
    Device-agnostic encoding for text processing.
    Handles encoding across different hardware platforms.
    """
    
    def __init__(self):
        self._profiler = HardwareProfiler()
        self._default_encoding = "utf-8"
    
    def encode_text(self, text: str, max_length: int = 512) -> List[int]:
        """
        Encode text in a device-agnostic way.
        Uses simple tokenization if no model is available.
        """
        words = text.lower().split()[:max_length]
        return [hash(w) % 50000 for w in words]
    
    def decode_tokens(self, tokens: List[int]) -> str:
        """Decode tokens back to text (placeholder)."""
        return f"<{len(tokens)} tokens>"
    
    def get_encoding_config(self) -> Dict[str, Any]:
        """Get encoding configuration for current device."""
        caps = self._profiler.get_capabilities()
        
        return {
            "device": caps.device_type,
            "max_batch_size": caps.optimal_batch_size,
            "use_fp16": caps.supports_fp16,
            "padding": "longest" if caps.device_type != "cpu" else "max_length",
            "truncation": True,
            "max_length": 512
        }


GLOBAL_PROFILER: Optional[HardwareProfiler] = None
GLOBAL_OLLAMA_MANAGER: Optional[OllamaQuantizationManager] = None
GLOBAL_BATCH_PROCESSOR: Optional[BatchProcessor] = None


def get_profiler() -> HardwareProfiler:
    """Get global hardware profiler."""
    global GLOBAL_PROFILER
    if GLOBAL_PROFILER is None:
        GLOBAL_PROFILER = HardwareProfiler()
    return GLOBAL_PROFILER


def get_ollama_manager() -> OllamaQuantizationManager:
    """Get global Ollama quantization manager."""
    global GLOBAL_OLLAMA_MANAGER
    if GLOBAL_OLLAMA_MANAGER is None:
        GLOBAL_OLLAMA_MANAGER = OllamaQuantizationManager()
    return GLOBAL_OLLAMA_MANAGER


def get_batch_processor() -> BatchProcessor:
    """Get global batch processor."""
    global GLOBAL_BATCH_PROCESSOR
    if GLOBAL_BATCH_PROCESSOR is None:
        GLOBAL_BATCH_PROCESSOR = BatchProcessor()
    return GLOBAL_BATCH_PROCESSOR
