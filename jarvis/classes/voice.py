"""
Voice command handler with configurable wake word detection.

Uses Google Speech Recognition with configurable wake words (Aetherius, Aether, JARVIS).
Supports ambient noise adjustment and offline fallback.
"""

import speech_recognition as sr
import os


class VoiceHandler:
    """
    Voice command handler with configurable wake word detection.
    
    Uses Google Speech Recognition with multiple wake words.
    Supports ambient noise adjustment and graceful offline fallback.
    """
    
    def __init__(self):
        """Initialize speech recognizer and microphone."""
        self.recognizer = sr.Recognizer()
        self.wake_words = ["aetherius", "aether", "jarvis"]
        self.offline_mode = os.getenv("VOICE_OFFLINE", "false").lower() == "true"
        try:
            self.microphone = sr.Microphone()
            self.enabled = True
        except Exception as e:
            print(f"⚠️ Microphone not available: {e}")
            self.enabled = False
    
    def add_wake_word(self, word: str) -> None:
        """Add a custom wake word."""
        if word.lower() not in self.wake_words:
            self.wake_words.append(word.lower())
    
    def remove_wake_word(self, word: str) -> None:
        """Remove a wake word."""
        if word.lower() in self.wake_words and len(self.wake_words) > 1:
            self.wake_words.remove(word.lower())
    
    def _contains_wake_word(self, text: str) -> bool:
        """Check if text contains any configured wake word."""
        text_lower = text.lower()
        return any(wake in text_lower for wake in self.wake_words)
    
    def _extract_command(self, text: str) -> str:
        """Extract command after wake word."""
        text_lower = text.lower()
        for wake in self.wake_words:
            if wake in text_lower:
                return text_lower.replace(wake, "").strip()
        return text_lower.strip()
    
    def listen_for_command(self):
        """
        Listen for configured wake words and capture command.
        
        Adjusts for ambient noise and uses Google's speech recognition.
        Returns command text if wake word detected, None otherwise.
        
        Returns:
            str or None: Captured command text after wake word, or None
        """
        if not self.enabled:
            return None
        
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                wake_list = ", ".join(w.title() for w in self.wake_words[:3])
                print(f"🎤 Listening for '{wake_list}'...", flush=True)
                
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                text = self.recognizer.recognize_google(audio).lower()  # type: ignore
                print(f"Heard: {text}", flush=True)
                
                if self._contains_wake_word(text):
                    command = self._extract_command(text)
                    return command if command else "help"
                
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            print("🔇 Could not understand audio", flush=True)
        except sr.RequestError as e:
            print(f"⚠️ Speech recognition service error: {e}", flush=True)
            if self.offline_mode:
                print("🔄 Offline mode: Voice commands unavailable", flush=True)
        except Exception as e:
            print(f"⚠️ Voice error: {e}", flush=True)
        
        return None
