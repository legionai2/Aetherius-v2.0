"""
Voice command handler with wake word detection.

Uses Google Speech Recognition to listen for the "JARVIS" wake word
and capture spoken commands. Supports ambient noise adjustment.
"""

import speech_recognition as sr


class VoiceHandler:
    """
    Voice command handler with wake word detection.
    
    Uses Google Speech Recognition to listen for the "JARVIS" wake word
    and capture spoken commands. Supports ambient noise adjustment.
    """
    
    def __init__(self):
        """Initialize speech recognizer and microphone."""
        self.recognizer = sr.Recognizer()
        try:
            self.microphone = sr.Microphone()
            self.enabled = True
        except Exception as e:
            print(f"⚠️ Microphone not available: {e}")
            self.enabled = False
    
    def listen_for_command(self):
        """
        Listen for wake word "JARVIS" and capture command.
        
        Adjusts for ambient noise and uses Google's speech recognition.
        Returns command text if wake word detected, None otherwise.
        
        Returns:
            str or None: Captured command text after "JARVIS", or None
        """
        if not self.enabled:
            return None
        
        try:
            with self.microphone as source:
                # Adjust for ambient noise (1 second calibration)
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("🎤 Listening for 'JARVIS'...", flush=True)
                
                # Listen for audio (timeout after 5 seconds)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                # Recognize speech using Google Web Speech API
                text = self.recognizer.recognize_google(audio).lower()  # type: ignore
                print(f"Heard: {text}", flush=True)
                
                # Check for wake word
                if "jarvis" in text:
                    # Extract command after wake word
                    command = text.replace("jarvis", "").strip()
                    return command if command else "help"
                
        except sr.WaitTimeoutError:
            # No speech detected within timeout - normal behavior
            pass
        except sr.UnknownValueError:
            # Speech unintelligible
            print("🔇 Could not understand audio", flush=True)
        except sr.RequestError as e:
            # API error (network issues, etc.)
            print(f"⚠️ Speech recognition service error: {e}", flush=True)
        except Exception as e:
            # Other errors (microphone access, etc.)
            print(f"⚠️ Voice error: {e}", flush=True)
        
        return None
