"""
CPU Pool - Shared ProcessPoolExecutor for CPU-bound tasks.
Used for OCR processing, TF-IDF scoring, and similarity computations.
"""

import atexit
import os
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeout
from typing import Any, List, Optional

from ..logger import get_logger

logger = get_logger(__name__)

MAX_WORKERS = min(4, os.cpu_count() or 2)
TASK_TIMEOUT = int(os.getenv("AETHERIUS_CPU_TIMEOUT", "30"))

_pool: ProcessPoolExecutor | None = None


def get_cpu_pool() -> ProcessPoolExecutor:
    """Get or create shared CPU pool (singleton)."""
    global _pool
    if _pool is None:
        _pool = ProcessPoolExecutor(max_workers=MAX_WORKERS)
        atexit.register(shutdown_pool)
        logger.info(f"CPU pool initialized with {MAX_WORKERS} workers")
    return _pool


def shutdown_pool():
    """Gracefully shutdown the CPU pool."""
    global _pool
    if _pool is not None:
        _pool.shutdown(wait=True, cancel_futures=True)
        _pool = None
        logger.info("CPU pool shutdown complete")


def run_in_process(func: Callable, *args, timeout: int = TASK_TIMEOUT) -> Any:
    """
    Run a function in a separate process.
    
    Args:
        func: Callable to execute (must be picklable)
        *args: Arguments to pass to the function
        timeout: Max seconds to wait (default: 30)
        
    Returns:
        Result of the function call
        
    Raises:
        TimeoutError: If task exceeds timeout
        Exception: Any exception raised by the function
    """
    pool = get_cpu_pool()
    future = pool.submit(func, *args)
    try:
        return future.result(timeout=timeout)
    except FuturesTimeout:
        logger.warning(f"CPU task timed out after {timeout}s")
        raise TimeoutError(f"Task exceeded {timeout}s timeout")


class PoolError(Exception):
    """Raised when pool tasks fail, signaling caller to use fallback."""
    pass


def map_in_processes(func: Callable, items: list[Any], timeout: int = TASK_TIMEOUT) -> list[Any]:
    """
    Map a function over items using multiple processes.
    Raises PoolError if any task fails, allowing caller to fallback.
    
    Args:
        func: Callable to apply to each item (must be picklable)
        items: List of items to process
        timeout: Max seconds per item (default: 30)
        
    Returns:
        List of results
        
    Raises:
        PoolError: If any task fails or times out (caller should fallback)
    """
    if not items:
        return []
    pool = get_cpu_pool()
    futures = [pool.submit(func, item) for item in items]
    results = []
    had_errors = False
    for future in futures:
        try:
            results.append(future.result(timeout=timeout))
        except FuturesTimeout:
            logger.warning("CPU map task timed out")
            had_errors = True
            results.append(None)
        except Exception as e:
            logger.error(f"CPU map task failed: {e}")
            had_errors = True
            results.append(None)

    if had_errors:
        raise PoolError("One or more pool tasks failed")
    return results


def _ocr_image(image_path: str) -> str:
    """OCR worker function (runs in separate process)."""
    import pytesseract
    from PIL import Image
    img = Image.open(image_path)
    return pytesseract.image_to_string(img)


def _score_note_chunk(args: tuple) -> list[tuple]:
    """Score a chunk of notes against a query vector (runs in separate process)."""
    import math
    import re
    from collections import Counter

    notes_chunk, query_tokens = args
    query_vec = Counter(query_tokens)

    def tokenize(text):
        return re.findall(r'\b[a-z]+\b', text.lower())

    def cosine_sim(vec1, vec2):
        intersection = set(vec1.keys()) & set(vec2.keys())
        dot = sum(vec1[k] * vec2[k] for k in intersection)
        mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v**2 for v in vec2.values()))
        return dot / (mag1 * mag2) if mag1 and mag2 else 0.0

    scored = []
    for note in notes_chunk:
        note_vec = Counter(tokenize(note['content']))
        sim = cosine_sim(query_vec, note_vec)
        if sim > 0:
            scored.append((note, sim))
    return scored


def _batch_similarity(args: tuple) -> list[tuple]:
    """Compute similarity for a batch of vectors (runs in separate process)."""
    import math
    from collections import Counter

    batch, query_vec_items = args
    query_vec = Counter(dict(query_vec_items))

    def cosine_sim(vec1, vec2):
        intersection = set(vec1.keys()) & set(vec2.keys())
        dot = sum(vec1[k] * vec2[k] for k in intersection)
        mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v**2 for v in vec2.values()))
        return dot / (mag1 * mag2) if mag1 and mag2 else 0.0

    results = []
    for item, vec_items in batch:
        vec = Counter(dict(vec_items))
        sim = cosine_sim(query_vec, vec)
        if sim > 0:
            results.append((item, sim))
    return results
