"""LLM Pooler - Multi-LLM feedback aggregation for Aetherius v2.0 with OODA error handling."""

import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
import requests
from datetime import datetime
from typing import List, Dict, Optional
from ..logger import get_logger, ooda_retry, safe_execute
from ..cache import memoize

logger = get_logger(__name__)

API_RATE_LIMIT = int(os.getenv("AETHERIUS_API_RATE_LIMIT", "100"))
RATE_LIMIT_WINDOW = int(os.getenv("AETHERIUS_RATE_LIMIT_WINDOW", "60"))

LLM_CONFIGS = {
    "openai": {"url": "https://api.openai.com/v1/chat/completions", "key_env": "OPENAI_API_KEY", "model": "gpt-4o-mini",
               "header": lambda k: {"Authorization": f"Bearer {k}", "Content-Type": "application/json"}},
    "anthropic": {"url": "https://api.anthropic.com/v1/messages", "key_env": "ANTHROPIC_API_KEY", "model": "claude-3-haiku-20240307",
                  "header": lambda k: {"x-api-key": k, "anthropic-version": "2023-06-01", "Content-Type": "application/json"}},
    "grok": {"url": "https://api.x.ai/v1/chat/completions", "key_env": "XAI_API_KEY", "model": "grok-3-mini-fast-latest",
             "header": lambda k: {"Authorization": f"Bearer {k}", "Content-Type": "application/json"}},
    "gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent",
               "key_env": "GEMINI_API_KEY", "model": "gemini-1.5-flash", "header": lambda k: {"Content-Type": "application/json"}}
}

SCORING_KEYWORDS = ["stoic", "wisdom", "virtue", "strength", "courage", "discipline", "action", "resilience"]


def _call_llm(name: str, prompt: str) -> dict:
    """Call a single LLM and return response with metadata. Wrapped with error handling."""
    config = LLM_CONFIGS.get(name)
    if not config:
        logger.warning(f"[OODA:OBSERVE] Unknown provider: {name}")
        return {"provider": name, "error": "Unknown provider", "response": None}
    api_key = os.getenv(config["key_env"])
    if not api_key:
        logger.debug(f"[OODA:ORIENT] Missing API key for {name}")
        return {"provider": name, "error": f"Missing {config['key_env']}", "response": None}
    try:
        if name == "anthropic":
            payload = {"model": config["model"], "max_tokens": 256, "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}]}
        elif name == "gemini":
            payload, url = {"contents": [{"parts": [{"text": prompt}]}]}, f"{config['url']}?key={api_key}"
        else:
            payload = {"model": config["model"], "messages": [{"role": "user", "content": prompt}], "max_tokens": 256}
        headers, url = config["header"](api_key), config["url"] if name != "gemini" else url
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if name == "anthropic":
            text = data.get("content", [{}])[0].get("text", "")
        elif name == "gemini":
            text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        else:
            text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        logger.debug(f"[OODA:ACT] {name} responded successfully")
        return {"provider": name, "response": text.strip(), "error": None, "latency_ms": resp.elapsed.total_seconds() * 1000}
    except requests.exceptions.Timeout:
        logger.warning(f"[OODA:OBSERVE] {name} API timeout - consider retry")
        return {"provider": name, "error": "Timeout", "response": None}
    except requests.exceptions.ConnectionError:
        logger.warning(f"[OODA:ORIENT] {name} connection failed - offline fallback triggered")
        return {"provider": name, "error": "Connection failed (offline?)", "response": None}
    except Exception as e:
        logger.error(f"[OODA:DECIDE] {name} API error: {e}", exc_info=True)
        return {"provider": name, "error": str(e), "response": None}


def _score_response(response: dict) -> int:
    """Score response by length, keywords, and structure."""
    if not response.get("response"):
        return 0
    text = response["response"].lower()
    score = min(len(text) // 20, 30) + sum(3 for kw in SCORING_KEYWORDS if kw in text)
    return score + 5 if any(c in response["response"] for c in [".", "—", ":"]) else score


@ooda_retry(max_attempts=2, delay=0.5, fallback={"error": "Pool failed after retries", "responses": []})
def pool_llms(prompt: str, providers: list = None) -> dict:
    """Send prompt to multiple LLMs and return ranked aggregated responses."""
    if providers is None:
        providers = [k for k in LLM_CONFIGS if os.getenv(LLM_CONFIGS[k]["key_env"])]
    if not providers:
        logger.info("[OODA:OBSERVE] No LLM API keys configured - operating offline")
        return {"error": "No LLM API keys configured", "responses": [], "offline": True}
    start = datetime.now()
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(lambda p: _call_llm(p, prompt), providers))
    for r in results:
        r["score"] = _score_response(r)
    ranked = sorted(results, key=lambda x: x["score"], reverse=True)
    metrics = {"total_time_ms": (datetime.now() - start).total_seconds() * 1000,
               "successful": sum(1 for r in results if r.get("response")),
               "failed": sum(1 for r in results if r.get("error")), "timestamp": datetime.now().isoformat()}
    logger.info(f"LLM Pooler: {metrics['successful']}/{len(providers)} successful in {metrics['total_time_ms']:.0f}ms")
    return {"responses": ranked, "metrics": metrics, "top_response": ranked[0] if ranked else None}


async def _call_llm_async(name: str, prompt: str) -> dict:
    """Async wrapper for LLM calls using asyncio.to_thread."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _call_llm, name, prompt)


async def pool_llms_async(prompt: str, providers: List[str] = None) -> dict:
    """
    Async version of pool_llms using asyncio.gather for concurrent requests.
    Falls back to sync version if event loop issues.
    
    Args:
        prompt: The query to send to LLMs
        providers: List of provider names (defaults to all with API keys)
        
    Returns:
        dict: Aggregated responses with rankings and metrics
    """
    if providers is None:
        providers = [k for k in LLM_CONFIGS if os.getenv(LLM_CONFIGS[k]["key_env"])]
    
    if not providers:
        logger.info("[OODA:OBSERVE] No LLM API keys configured - operating offline")
        return {"error": "No LLM API keys configured", "responses": [], "offline": True}
    
    start = datetime.now()
    
    try:
        tasks = [_call_llm_async(p, prompt) for p in providers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        processed = []
        for i, r in enumerate(results):
            if isinstance(r, Exception):
                processed.append({"provider": providers[i], "error": str(r), "response": None})
            else:
                processed.append(r)
        
        for r in processed:
            r["score"] = _score_response(r)
        
        ranked = sorted(processed, key=lambda x: x["score"], reverse=True)
        
    except Exception as e:
        logger.warning(f"[ASYNC] Falling back to sync: {e}")
        return pool_llms(prompt, providers)
    
    metrics = {
        "total_time_ms": (datetime.now() - start).total_seconds() * 1000,
        "successful": sum(1 for r in processed if r.get("response")),
        "failed": sum(1 for r in processed if r.get("error")),
        "timestamp": datetime.now().isoformat(),
        "async": True
    }
    
    logger.info(f"LLM Pooler (async): {metrics['successful']}/{len(providers)} successful in {metrics['total_time_ms']:.0f}ms")
    return {"responses": ranked, "metrics": metrics, "top_response": ranked[0] if ranked else None}


def run_pool_async(prompt: str, providers: List[str] = None) -> dict:
    """
    Helper to run async pool from sync code.
    
    Args:
        prompt: The query to send
        providers: Optional list of provider names
        
    Returns:
        dict: Aggregated responses
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            return pool_llms(prompt, providers)
        return loop.run_until_complete(pool_llms_async(prompt, providers))
    except RuntimeError:
        return asyncio.run(pool_llms_async(prompt, providers))
