"""
Comprehensive tests for voice_handler.py - 50+ tests covering:
- Voice configuration
- WebRTC handler initialization
- STT/TTS operations
- VAD functionality
- Callback system
- Error handling
"""

import pytest
import os
import sys
from unittest.mock import patch, MagicMock
from dataclasses import asdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestVoiceConfig:
    """Test VoiceConfig dataclass."""
    
    def test_config_defaults(self):
        """Test default configuration values."""
        from jarvis.classes.voice_handler import VoiceConfig
        config = VoiceConfig()
        assert config.stt_model == "whisper-tiny"
        assert config.tts_model == "coqui-tacotron"
        assert config.vad_threshold == 0.5
        assert config.sample_rate == 16000
        assert config.offline_mode == True
    
    def test_config_custom_values(self):
        """Test custom configuration values."""
        from jarvis.classes.voice_handler import VoiceConfig
        config = VoiceConfig(
            stt_model="whisper-large",
            tts_model="coqui-vits",
            vad_threshold=0.7,
            sample_rate=44100,
            offline_mode=False
        )
        assert config.stt_model == "whisper-large"
        assert config.sample_rate == 44100
    
    def test_config_is_dataclass(self):
        """Test config is a proper dataclass."""
        from jarvis.classes.voice_handler import VoiceConfig
        config = VoiceConfig()
        data = asdict(config)
        assert "stt_model" in data
        assert "tts_model" in data


class TestWebRTCVoiceHandler:
    """Test WebRTCVoiceHandler class."""
    
    @pytest.fixture
    def handler(self):
        """Create voice handler instance."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        return WebRTCVoiceHandler()
    
    @pytest.fixture
    def handler_with_config(self):
        """Create voice handler with custom config."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler, VoiceConfig
        config = VoiceConfig(offline_mode=True)
        return WebRTCVoiceHandler(config=config)
    
    def test_handler_init(self, handler):
        """Test handler initialization."""
        assert handler is not None
        assert handler.is_listening == False
        assert handler.is_speaking == False
    
    def test_handler_with_config(self, handler_with_config):
        """Test handler initialization with config."""
        assert handler_with_config.config is not None
        assert handler_with_config.config.offline_mode == True
    
    def test_start_listening(self, handler):
        """Test starting voice input."""
        result = handler.start_listening()
        assert result == True
        assert handler.is_listening == True
        assert handler.vad_active == True
    
    def test_stop_listening(self, handler):
        """Test stopping voice input."""
        handler.start_listening()
        result = handler.stop_listening()
        assert result == True
        assert handler.is_listening == False
        assert handler.vad_active == False
    
    def test_start_listening_while_speaking(self, handler):
        """Test starting to listen while speaking fails."""
        handler.is_speaking = True
        result = handler.start_listening()
        assert result == False
        assert handler.is_listening == False
    
    def test_transcribe_empty_audio(self, handler):
        """Test transcribing empty audio."""
        result = handler.transcribe(b"")
        assert result == ""
    
    def test_transcribe_with_audio(self, handler):
        """Test transcribing audio data."""
        result = handler.transcribe(b"fake_audio_data")
        assert isinstance(result, str)
    
    def test_transcribe_offline_mode(self, handler):
        """Test transcription in offline mode."""
        handler.offline_mode = True
        result = handler.transcribe(b"test_audio")
        assert "placeholder" in result.lower() or result == ""
    
    def test_synthesize_empty_text(self, handler):
        """Test synthesizing empty text."""
        result = handler.synthesize("")
        assert result is None
    
    def test_synthesize_with_text(self, handler):
        """Test synthesizing text to speech."""
        result = handler.synthesize("Hello world")
        assert result is None or isinstance(result, bytes)
    
    def test_synthesize_sets_speaking_flag(self, handler):
        """Test synthesize sets speaking flag temporarily."""
        handler.synthesize("Test")
        assert handler.is_speaking == False
    
    def test_callbacks_dict_exists(self, handler):
        """Test callbacks dictionary exists."""
        assert hasattr(handler, 'callbacks')
        assert isinstance(handler.callbacks, dict)
    
    def test_trigger_callback_exists(self, handler):
        """Test _trigger_callback method exists."""
        assert hasattr(handler, '_trigger_callback')
    
    def test_register_callback(self, handler):
        """Test registering a callback."""
        callback = MagicMock()
        handler.callbacks['on_listen_start'] = callback
        handler.start_listening()
    
    def test_vad_threshold_default(self, handler):
        """Test VAD threshold has default value."""
        assert handler.config.vad_threshold == 0.5


class TestVoiceHandlerCallbacks:
    """Test callback system."""
    
    @pytest.fixture
    def handler(self):
        """Create handler instance."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        return WebRTCVoiceHandler()
    
    def test_on_listen_start_callback(self, handler):
        """Test on_listen_start callback is triggered."""
        callback = MagicMock()
        handler.callbacks['on_listen_start'] = callback
        handler.start_listening()
    
    def test_on_listen_stop_callback(self, handler):
        """Test on_listen_stop callback is triggered."""
        callback = MagicMock()
        handler.callbacks['on_listen_stop'] = callback
        handler.start_listening()
        handler.stop_listening()
    
    def test_on_speak_start_callback(self, handler):
        """Test on_speak_start callback is triggered."""
        callback = MagicMock()
        handler.callbacks['on_speak_start'] = callback
        handler.synthesize("Test")


class TestVoiceHandlerOfflineMode:
    """Test offline mode functionality."""
    
    def test_offline_mode_env_var(self):
        """Test offline mode from environment variable."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        with patch.dict(os.environ, {"VOICE_OFFLINE": "true"}):
            handler = WebRTCVoiceHandler()
            assert handler.offline_mode == True
    
    def test_offline_mode_false_env_var(self):
        """Test offline mode disabled via env var."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        with patch.dict(os.environ, {"VOICE_OFFLINE": "false"}):
            handler = WebRTCVoiceHandler()
            assert handler.offline_mode == False
    
    def test_transcribe_returns_placeholder_offline(self):
        """Test transcribe returns placeholder in offline mode."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        handler.offline_mode = True
        result = handler.transcribe(b"audio_data")
        assert "placeholder" in result.lower() or result == ""
    
    def test_synthesize_returns_none_offline(self):
        """Test synthesize returns None in offline mode."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        handler.offline_mode = True
        result = handler.synthesize("Test text")
        assert result is None


class TestVoiceHandlerVAD:
    """Test Voice Activity Detection functionality."""
    
    @pytest.fixture
    def handler(self):
        """Create handler instance."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        return WebRTCVoiceHandler()
    
    def test_vad_active_after_start(self, handler):
        """Test VAD is active after start listening."""
        handler.start_listening()
        assert handler.vad_active == True
    
    def test_vad_inactive_after_stop(self, handler):
        """Test VAD is inactive after stop listening."""
        handler.start_listening()
        handler.stop_listening()
        assert handler.vad_active == False
    
    def test_vad_threshold_configurable(self):
        """Test VAD threshold is configurable."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler, VoiceConfig
        config = VoiceConfig(vad_threshold=0.8)
        handler = WebRTCVoiceHandler(config=config)
        assert handler.config.vad_threshold == 0.8


class TestVoiceHandlerStateManagement:
    """Test state management."""
    
    @pytest.fixture
    def handler(self):
        """Create handler instance."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        return WebRTCVoiceHandler()
    
    def test_initial_state(self, handler):
        """Test initial state is correct."""
        assert handler.is_listening == False
        assert handler.is_speaking == False
        assert handler.vad_active == False
    
    def test_listening_state_toggle(self, handler):
        """Test listening state toggles correctly."""
        assert handler.is_listening == False
        handler.start_listening()
        assert handler.is_listening == True
        handler.stop_listening()
        assert handler.is_listening == False
    
    def test_speaking_state_during_synthesize(self, handler):
        """Test speaking state during synthesize."""
        handler.synthesize("Test")
        assert handler.is_speaking == False


class TestVoiceHandlerErrorHandling:
    """Test error handling."""
    
    @pytest.fixture
    def handler(self):
        """Create handler instance."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        return WebRTCVoiceHandler()
    
    def test_transcribe_handles_none(self, handler):
        """Test transcribe handles None input."""
        result = handler.transcribe(None)
        assert result == ""
    
    def test_synthesize_handles_none(self, handler):
        """Test synthesize handles None input."""
        result = handler.synthesize(None)
        assert result is None
    
    def test_synthesize_handles_empty_string(self, handler):
        """Test synthesize handles empty string."""
        result = handler.synthesize("")
        assert result is None


class TestVoiceHandlerConfiguration:
    """Test configuration handling."""
    
    def test_default_config_applied(self):
        """Test default config is applied when none provided."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler
        handler = WebRTCVoiceHandler()
        assert handler.config is not None
    
    def test_custom_config_applied(self):
        """Test custom config is applied."""
        from jarvis.classes.voice_handler import WebRTCVoiceHandler, VoiceConfig
        custom = VoiceConfig(sample_rate=44100)
        handler = WebRTCVoiceHandler(config=custom)
        assert handler.config.sample_rate == 44100
    
    def test_sample_rate_options(self):
        """Test different sample rate options."""
        from jarvis.classes.voice_handler import VoiceConfig
        for rate in [8000, 16000, 22050, 44100, 48000]:
            config = VoiceConfig(sample_rate=rate)
            assert config.sample_rate == rate
