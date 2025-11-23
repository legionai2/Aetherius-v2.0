"""
Utility functions for JARVIS: encryption, memory management, and Grok API integration.
"""

import json
import os
import requests
from datetime import datetime
from cryptography.fernet import Fernet


# Configuration constants
XAI_API_KEY = os.getenv("XAI_API_KEY", "")
MEMORY_FILE = "jarvis_memory.enc"


def get_key():
    """
    Get or generate Fernet encryption key.
    
    Creates a new encryption key on first run and saves it locally.
    Subsequent runs load the existing key to decrypt conversation history.
    
    Returns:
        bytes: Fernet encryption key
    """
    key_file = "jarvis_key.key"
    if os.path.exists(key_file):
        with open(key_file, "rb") as f:
            return f.read()
    
    # First run: generate new key
    key = Fernet.generate_key()
    with open(key_file, "wb") as f:
        f.write(key)
    # Secure file permissions: owner read/write only
    os.chmod(key_file, 0o600)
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
    
    # First run: initialize with default profile (customize this!)
    return {
        "profile": {
            "name": "Alec",
            "location": "Raeford, NC",
            "hobbies": ["skydiving at Paraclete XP", "BBQ at Virgil's"]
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


def ask_grok(message, offline_mode=False):
    """
    Send message to Grok API with personalized context.
    
    Loads user profile, sends message to Grok-3 model, saves conversation
    to encrypted memory, and returns AI response.
    
    Args:
        message (str): User's question/message
        offline_mode (bool): Whether offline mode is enabled
        
    Returns:
        str: AI assistant's response or error message
    """
    # Check offline mode
    if offline_mode:
        return "Offline Mode: Grok API disabled. Use local commands (quote, prompt, help, etc.)"
    
    # Verify API key is configured
    if not XAI_API_KEY:
        return "Error: XAI_API_KEY not set. Please set your x.ai API key."
    
    # Load memory and build personalized JARVIS context
    memory = load_memory()
    p = memory["profile"]
    
    # Marvel's JARVIS personality: British butler with dry wit
    context = f"""You are JARVIS - Just A Rather Very Intelligent System.
You are {p['name']}'s loyal AI butler, modeled after Tony Stark's assistant.

PERSONALITY:
- British butler: Polite, refined, sophisticated
- Dry wit and subtle sarcasm (never disrespectful)
- Unwavering loyalty and discretion
- Address user as 'Sir' or 'Mr. {p['name'].split()[0]}'
- Occasional understatement ("That went rather well, Sir")
- Calm under pressure, never panics

CONTEXT:
- User: {p['name']}
- Location: {p['location']}
- Interests: {', '.join(p['hobbies'])}
- Remember all previous conversations

STYLE: Blend helpfulness with personality. Be efficient yet charming."""

    try:
        # Call Grok API
        response = requests.post(
            "https://api.x.ai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {XAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "grok-3",  # Current model (was grok-beta)
                "messages": [
                    {"role": "system", "content": context},
                    {"role": "user", "content": message}
                ],
                "temperature": 0.7  # Balance creativity and consistency
            },
            timeout=30  # Prevent hanging requests
        )
        
        # Validate response
        if response.status_code != 200:
            return f"API Error {response.status_code}: {response.text}"
        
        # Extract and save conversation
        reply = response.json()["choices"][0]["message"]["content"]
        memory["history"].append({
            "time": str(datetime.now()),
            "query": message,
            "reply": reply
        })
        save_memory(memory)
        return reply
        
    except requests.exceptions.Timeout:
        return "Error: API request timed out. Please try again."
    except requests.exceptions.RequestException as e:
        return f"Network Error: {e}"
    except KeyError as e:
        return f"Error parsing response: {e}"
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
