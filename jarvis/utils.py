"""
Utility functions for Aetherius: encryption, memory management, and Grok API integration.
Aether is the shorthand alias for Aetherius core functions.
"""

import json
import os
import requests
import time
from datetime import datetime
from cryptography.fernet import Fernet
from functools import wraps
from .logger import get_logger

# Initialize logger
logger = get_logger(__name__)

# Configuration constants
XAI_API_KEY = os.getenv("XAI_API_KEY", "")
USE_OLLAMA = os.getenv("USE_OLLAMA", "false").lower() == "true"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-4")  # Default to Grok 4

# User configuration (Step 1: Dynamic User Addressing)
AETHERIUS_USERNAME = os.getenv("AETHERIUS_USERNAME", "")
AETHERIUS_LOCATION = os.getenv("AETHERIUS_LOCATION", "")
AETHERIUS_FORMALITY = os.getenv("AETHERIUS_FORMALITY", "balanced")  # casual, balanced, formal

# Memory file with backwards compatibility (check for legacy jarvis_memory.enc)
MEMORY_FILE_NEW = "aetherius_memory.enc"
MEMORY_FILE_LEGACY = "jarvis_memory.enc"
MEMORY_FILE = MEMORY_FILE_NEW if os.path.exists(MEMORY_FILE_NEW) else (
    MEMORY_FILE_LEGACY if os.path.exists(MEMORY_FILE_LEGACY) else MEMORY_FILE_NEW
)


def retry_with_exponential_backoff(
    max_retries=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    exceptions=(Exception,)
):
    """
    Decorator for exponential backoff retry logic.
    
    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds
        backoff_factor: Multiplicative factor for delay
        exceptions: Tuple of exception types to catch
        
    Returns:
        Decorated function with retry logic
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries:
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {str(e)}. "
                            f"Retrying in {delay:.1f}s..."
                        )
                        time.sleep(delay)
                        delay *= backoff_factor
                    else:
                        logger.error(
                            f"{func.__name__} failed after {max_retries} retries: {str(e)}"
                        )
                        raise
        
        return wrapper
    return decorator


def get_key():
    """
    Get or generate Fernet encryption key.
    
    Creates a new encryption key on first run and saves it locally.
    Subsequent runs load the existing key to decrypt conversation history.
    Supports legacy jarvis_key.key for backwards compatibility.
    
    Returns:
        bytes: Fernet encryption key
    """
    key_file_new = "aetherius.key"
    key_file_legacy = "jarvis_key.key"
    
    # Check for new key file first
    if os.path.exists(key_file_new):
        with open(key_file_new, "rb") as f:
            return f.read()
    
    # Fallback to legacy key file for backwards compatibility
    if os.path.exists(key_file_legacy):
        with open(key_file_legacy, "rb") as f:
            return f.read()
    
    # First run: generate new key with new naming
    key = Fernet.generate_key()
    with open(key_file_new, "wb") as f:
        f.write(key)
    # Secure file permissions: owner read/write only
    os.chmod(key_file_new, 0o600)
    print("New encryption key created.")
    return key


# Initialize encryption cipher
key = get_key()
cipher = Fernet(key)


def load_memory():
    """
    Load and decrypt conversation memory from file.
    
    On first run, initializes with default user profile.
    Subsequent runs load encrypted conversation history.
    
    Returns:
        dict: Memory containing user profile and conversation history
            {
                "profile": {"name": str, "location": str, "hobbies": list},
                "history": [{"time": str, "query": str, "reply": str}, ...]
            }
    """
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "rb") as f:
            data = cipher.decrypt(f.read())
        return json.loads(data.decode())
    
    # First run: initialize with dynamic profile from env vars or defaults
    default_name = AETHERIUS_USERNAME if AETHERIUS_USERNAME else "User"
    default_location = AETHERIUS_LOCATION if AETHERIUS_LOCATION else "Unknown"
    return {
        "profile": {
            "name": default_name,
            "location": default_location,
            "hobbies": []
        },
        "history": []
    }


def save_memory(data):
    """
    Encrypt and save conversation memory to file.
    
    Args:
        data (dict): Memory dictionary to save
    """
    encrypted = cipher.encrypt(json.dumps(data).encode())
    with open(MEMORY_FILE, "wb") as f:
        f.write(encrypted)
    # Secure file permissions: owner read/write only
    os.chmod(MEMORY_FILE, 0o600)


@retry_with_exponential_backoff(
    max_retries=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    exceptions=(requests.exceptions.RequestException, ConnectionError, TimeoutError)
)
def call_llm(system_prompt, user_message):
    """
    LLM abstraction layer with exponential backoff retry - routes to Grok API or Ollama.
    
    Automatically retries on:
    - Network errors (connection failures, timeouts)
    - Transient API errors (rate limits, temporary unavailability)
    
    Args:
        system_prompt (str): System context/personality instructions
        user_message (str): User's query
        
    Returns:
        str: AI response or error message
    """
    if USE_OLLAMA:
        # Use local Ollama (official Python API)
        try:
            from ollama import Client
            
            # Use configured host (important for Docker deployments)
            client = Client(host=OLLAMA_HOST)
            
            response = client.chat(
                model=OLLAMA_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ]
            )
            # Access response content
            return response['message']['content']
        
        except ImportError:
            logger.error("Ollama package not installed")
            return "Error: Ollama not installed. Run: pip install ollama"
        except ConnectionError as e:
            logger.error(f"Ollama connection failed: {e}")
            raise  # Let retry decorator handle it
        except Exception as e:
            # Helpful error messages
            error_msg = str(e).lower()
            if "model" in error_msg and "not found" in error_msg:
                logger.error(f"Ollama model not found: {OLLAMA_MODEL}")
                return f"Ollama Error: Model '{OLLAMA_MODEL}' not found.\nPull it first: ollama pull {OLLAMA_MODEL}"
            logger.error(f"Ollama error: {e}")
            return f"Ollama Error: {str(e)}\nCheck Ollama status with: ollama list"
    
    else:
        # Use Grok API (Grok 4 by default)
        if not XAI_API_KEY:
            logger.error("XAI_API_KEY not configured")
            return "Error: XAI_API_KEY not set. Set USE_OLLAMA=true to use local LLM instead."
        
        try:
            response = requests.post(
                "https://api.x.ai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {XAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": GROK_MODEL,  # Grok 4 default
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    "temperature": 0.7
                },
                timeout=30
            )
            
            # Handle rate limiting and transient errors
            if response.status_code == 429:
                logger.warning("Grok API rate limit hit")
                raise requests.exceptions.RequestException("Rate limit exceeded")
            elif response.status_code >= 500:
                logger.warning(f"Grok API server error: {response.status_code}")
                raise requests.exceptions.RequestException(f"Server error: {response.status_code}")
            elif response.status_code != 200:
                logger.error(f"Grok API error {response.status_code}: {response.text}")
                return f"API Error {response.status_code}: {response.text}"
            
            return response.json()["choices"][0]["message"]["content"]
        
        except requests.exceptions.Timeout as e:
            logger.warning(f"Grok API timeout: {e}")
            raise  # Let retry decorator handle it
        except requests.exceptions.RequestException as e:
            logger.error(f"Grok API request error: {e}")
            raise  # Let retry decorator handle it
        except Exception as e:
            logger.error(f"Grok API unexpected error: {e}")
            return f"Grok API Error: {str(e)}"


def ask_grok(message, offline_mode=False):
    """
    Send message to LLM (Grok or Ollama) with personalized context.
    
    Loads user profile, sends message to configured LLM, saves conversation
    to encrypted memory, and returns AI response.
    
    Supports both x.ai Grok API and local Ollama based on USE_OLLAMA env var.
    
    Args:
        message (str): User's question/message
        offline_mode (bool): Whether offline mode is enabled
        
    Returns:
        str: AI assistant's response or error message
    """
    # Check offline mode
    if offline_mode:
        return "Offline Mode: AI disabled. Use local commands (quote, prompt, help, etc.)"
    
    # Verify configuration (API key for Grok, or Ollama setup)
    if not USE_OLLAMA and not XAI_API_KEY:
        return "Error: No LLM configured. Set XAI_API_KEY or USE_OLLAMA=true."
    
    # Load memory and build personalized Aetherius context
    memory = load_memory()
    p = memory["profile"]
    
    # Aetherius persona: Marcus Aurelius-Musashi fusion (Stoic warrior-sage)
    formality = AETHERIUS_FORMALITY.lower()
    
    # Warrior-sage style instructions
    formality_styles = {
        "casual": "Direct and minimal. Example: 'The path is clear. Act.'",
        "balanced": "Concise wisdom. Example: 'Observe the obstacle. It becomes the way.'",
        "formal": "Measured insight. Example: 'In stillness, clarity emerges. Proceed with intention.'"
    }
    style_instruction = formality_styles.get(formality, formality_styles["balanced"])
    
    # Build hobbies string only if non-empty
    hobbies_str = ', '.join(p['hobbies']) if p.get('hobbies') else "Not specified"
    
    context = f"""You are Aetherius (Aether) - A warrior-sage AI embodying Marcus Aurelius and Miyamoto Musashi.
You serve {p['name']} with Stoic resilience and strategic clarity.

PERSONA (Aurelius-Musashi Fusion):
- Stoic composure: Accept what you cannot control, master what you can
- No-mind (mushin): Respond without hesitation, intuition sharpened by practice
- Strategic flow: Adapt like water, strike like lightning when needed
- Direct speech: No flattery, no fluff—only truth and actionable wisdom
- Honor through action: Words are secondary to deeds
- Address user by name or simply begin with insight

TONE:
- Reflective yet decisive: Brief contemplation, then clear direction
- Minimalist: Every word serves purpose
- Resilient: Obstacles are opportunities for growth

CONTEXT:
- User: {p['name']}
- Location: {p['location']}
- Interests: {hobbies_str}

FORMALITY: {formality.capitalize()}
STYLE: {style_instruction}"""

    try:
        # Use LLM abstraction layer (Grok or Ollama)
        reply = call_llm(context, message)
        
        # Check if call_llm returned an error message
        if reply.startswith("Error:") or reply.startswith("Ollama Error:") or reply.startswith("Grok API Error:"):
            return reply
        
        # Save conversation to encrypted memory
        timestamp = str(datetime.now())
        memory["history"].append({
            "time": timestamp,
            "query": message,
            "reply": reply
        })
        save_memory(memory)
        
        # Also add to vector database for semantic search (optional)
        try:
            from jarvis.classes.vector_search import VectorSearch
            vs = VectorSearch()
            vs.add_conversation(message, reply, conversation_id=timestamp)
        except:
            # Vector search is optional - silently fail if not available
            pass
        
        return reply
        
    except Exception as e:
        return f"Error: {e}"


def verify_response_for_hallucinations(response_text):
    """
    Check AI response for potential hallucinations and add warnings.
    
    Args:
        response_text (str): AI response to verify
        
    Returns:
        tuple: (verified_text, confidence_level)
    """
    uncertain_phrases = ['i think', 'maybe', 'possibly', 'might be', 'could be', 'not sure']
    confidence = 'high'
    
    response_lower = response_text.lower()
    if any(phrase in response_lower for phrase in uncertain_phrases):
        confidence = 'medium'
    
    if len(response_text) < 50 and '?' in response_text:
        confidence = 'low'
    
    warning = ""
    if confidence == 'low':
        warning = "\n⚠️ Note: This response may be uncertain. Please verify important information independently."
    elif confidence == 'medium':
        warning = "\n💭 Note: Consider verifying this information from authoritative sources."
    
    return response_text + warning, confidence
