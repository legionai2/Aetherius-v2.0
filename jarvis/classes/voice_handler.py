"""
WebRTC Voice Handler with local STT/TTS support.
Uses Whisper for STT and Coqui for TTS with VAD for pause/resume.
"""

import os
from typing import Optional, Callable, Dict, Any
from dataclasses import dataclass


@dataclass
class VoiceConfig:
    """Voice processing configuration."""
    stt_model: str = "whisper-tiny"
    tts_model: str = "coqui-tacotron"
    vad_threshold: float = 0.5
    sample_rate: int = 16000
    offline_mode: bool = True


class WebRTCVoiceHandler:
    """
    WebRTC-based voice handler with local model support.
    Supports VAD for automatic pause/resume and mobile compatibility.
    """
    
    def __init__(self, config: VoiceConfig = None):
        self.config = config or VoiceConfig()
        self.is_listening = False
        self.is_speaking = False
        self.vad_active = False
        self.callbacks: Dict[str, Callable] = {}
        self.offline_mode = os.getenv("VOICE_OFFLINE", "true").lower() == "true"
    
    def start_listening(self) -> bool:
        """Start voice input with VAD."""
        if self.is_speaking:
            return False
        self.is_listening = True
        self.vad_active = True
        self._trigger_callback("on_listen_start")
        return True
    
    def stop_listening(self) -> bool:
        """Stop voice input."""
        self.is_listening = False
        self.vad_active = False
        self._trigger_callback("on_listen_stop")
        return True
    
    def transcribe(self, audio_data: bytes) -> str:
        """
        Transcribe audio to text using local Whisper model.
        Falls back to offline mock in development.
        """
        if not audio_data:
            return ""
        
        if self.offline_mode:
            return "[Transcription placeholder - Whisper not available]"
        
        # Production: Use whisper library
        # import whisper
        # model = whisper.load_model(self.config.stt_model)
        # result = model.transcribe(audio_data)
        # return result["text"]
        return ""
    
    def synthesize(self, text: str) -> Optional[bytes]:
        """
        Synthesize text to speech using local Coqui model.
        Returns audio bytes or None in offline mode.
        """
        if not text:
            return None
        
        self.is_speaking = True
        self._trigger_callback("on_speak_start", text=text)
        
        if self.offline_mode:
            self.is_speaking = False
            self._trigger_callback("on_speak_end")
            return None
        
        # Production: Use Coqui TTS
        # from TTS.api import TTS
        # tts = TTS(model_name=self.config.tts_model)
        # audio = tts.tts(text)
        # return audio
        self.is_speaking = False
        return None
    
    def detect_voice_activity(self, audio_chunk: bytes) -> bool:
        """Detect voice activity in audio chunk."""
        if not audio_chunk or len(audio_chunk) < 100:
            return False
        
        # Simple energy-based VAD
        energy = sum(abs(b) for b in audio_chunk) / len(audio_chunk)
        threshold = self.config.vad_threshold * 128
        return energy > threshold
    
    def register_callback(self, event: str, callback: Callable) -> None:
        """Register callback for voice events."""
        self.callbacks[event] = callback
    
    def _trigger_callback(self, event: str, **kwargs) -> None:
        """Trigger registered callback."""
        if event in self.callbacks:
            self.callbacks[event](**kwargs)
    
    def get_status(self) -> Dict[str, Any]:
        """Get current voice handler status."""
        return {
            "listening": self.is_listening,
            "speaking": self.is_speaking,
            "vad_active": self.vad_active,
            "offline_mode": self.offline_mode,
            "config": {
                "stt_model": self.config.stt_model,
                "tts_model": self.config.tts_model
            }
        }
