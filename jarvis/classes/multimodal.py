"""
Multimodal Capabilities - Image and audio processing foundation for Aetherius v2.0

Features:
- Image analysis (OCR, object detection, scene understanding)
- Audio transcription (via Whisper integration)
- Multimodal context for LLM queries
- Long-term memory via vector storage
"""

import os
import base64
import hashlib
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from dataclasses import dataclass
from enum import Enum

from ..logger import get_logger, safe_execute
from ..compat import feature_flag

logger = get_logger(__name__)

MULTIMODAL_ENABLED = os.getenv("AETHERIUS_MULTIMODAL", "false").lower() == "true"


class MediaType(Enum):
    """Supported media types."""
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    DOCUMENT = "document"


@dataclass
class MediaAsset:
    """Represents a media asset for multimodal processing."""
    path: str
    media_type: MediaType
    mime_type: str = ""
    size_bytes: int = 0
    checksum: str = ""
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if not self.checksum and os.path.exists(self.path):
            with open(self.path, "rb") as f:
                self.checksum = hashlib.sha256(f.read()).hexdigest()


class ImageAnalyzer:
    """
    Image analysis using OCR and AI vision.
    
    Supports:
    - Text extraction (OCR via pytesseract)
    - Scene description (via LLM vision API)
    - Object detection (placeholder for future integration)
    """
    
    SUPPORTED_FORMATS = [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"]
    
    def __init__(self):
        self._ocr_available = self._check_ocr()
        self._cache: Dict[str, Dict] = {}
    
    def _check_ocr(self) -> bool:
        """Check if OCR dependencies are available."""
        try:
            import pytesseract
            from PIL import Image
            return True
        except ImportError:
            logger.debug("[MULTIMODAL] OCR not available (missing pytesseract/PIL)")
            return False
    
    def is_supported(self, file_path: str) -> bool:
        """Check if file format is supported."""
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_FORMATS
    
    def extract_text(self, image_path: str) -> str:
        """
        Extract text from image using OCR.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text or empty string
        """
        if not self._ocr_available:
            return ""
        
        cache_key = f"ocr:{image_path}"
        if cache_key in self._cache:
            return self._cache[cache_key].get("text", "")
        
        try:
            from PIL import Image
            import pytesseract
            
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img)
            
            self._cache[cache_key] = {"text": text.strip()}
            return text.strip()
        except Exception as e:
            logger.error(f"[OCR] Failed: {e}")
            return ""
    
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """Get image metadata and dimensions."""
        try:
            from PIL import Image
            
            img = Image.open(image_path)
            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "size_bytes": os.path.getsize(image_path)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def encode_base64(self, image_path: str) -> str:
        """Encode image to base64 for API transmission."""
        try:
            with open(image_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            logger.error(f"[IMAGE] Base64 encode failed: {e}")
            return ""
    
    def analyze_with_llm(self, image_path: str, query: str = "Describe this image") -> str:
        """
        Analyze image using LLM vision capabilities.
        Placeholder for integration with vision-capable models.
        """
        if not os.path.exists(image_path):
            return "Image not found"
        
        text = self.extract_text(image_path)
        info = self.get_image_info(image_path)
        
        description = f"Image: {info.get('width', '?')}x{info.get('height', '?')} {info.get('format', 'unknown')}"
        if text:
            description += f"\nExtracted text: {text[:500]}"
        
        return description
    
    def clear_cache(self):
        """Clear analysis cache."""
        self._cache.clear()


class AudioProcessor:
    """
    Audio processing with transcription support.
    
    Supports:
    - Audio transcription (via Whisper/SpeechRecognition)
    - Audio metadata extraction
    - Voice activity detection (placeholder)
    """
    
    SUPPORTED_FORMATS = [".wav", ".mp3", ".flac", ".ogg", ".m4a", ".webm"]
    
    def __init__(self):
        self._whisper_available = self._check_whisper()
        self._sr_available = self._check_speech_recognition()
    
    def _check_whisper(self) -> bool:
        """Check if Whisper is available."""
        try:
            import whisper
            return True
        except ImportError:
            return False
    
    def _check_speech_recognition(self) -> bool:
        """Check if SpeechRecognition is available."""
        try:
            import speech_recognition as sr
            return True
        except ImportError:
            return False
    
    def is_supported(self, file_path: str) -> bool:
        """Check if audio format is supported."""
        ext = Path(file_path).suffix.lower()
        return ext in self.SUPPORTED_FORMATS
    
    def transcribe(self, audio_path: str, language: str = "en") -> str:
        """
        Transcribe audio to text.
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: en)
            
        Returns:
            Transcribed text
        """
        if self._whisper_available:
            return self._transcribe_whisper(audio_path, language)
        elif self._sr_available:
            return self._transcribe_sr(audio_path)
        else:
            return "[Audio transcription unavailable - install whisper or speech_recognition]"
    
    def _transcribe_whisper(self, audio_path: str, language: str) -> str:
        """Transcribe using OpenAI Whisper."""
        try:
            import whisper
            model = whisper.load_model("base")
            result = model.transcribe(audio_path, language=language)
            return result.get("text", "")
        except Exception as e:
            logger.error(f"[WHISPER] Transcription failed: {e}")
            return f"[Whisper error: {e}]"
    
    def _transcribe_sr(self, audio_path: str) -> str:
        """Transcribe using SpeechRecognition."""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(audio_path) as source:
                audio = recognizer.record(source)
            
            return recognizer.recognize_google(audio)
        except Exception as e:
            logger.error(f"[SR] Transcription failed: {e}")
            return f"[SpeechRecognition error: {e}]"
    
    def get_audio_info(self, audio_path: str) -> Dict[str, Any]:
        """Get audio metadata."""
        try:
            import wave
            
            with wave.open(audio_path, 'rb') as w:
                return {
                    "channels": w.getnchannels(),
                    "sample_width": w.getsampwidth(),
                    "framerate": w.getframerate(),
                    "frames": w.getnframes(),
                    "duration_seconds": w.getnframes() / w.getframerate()
                }
        except Exception:
            return {
                "size_bytes": os.path.getsize(audio_path) if os.path.exists(audio_path) else 0
            }


class MultimodalContext:
    """
    Manages multimodal context for LLM queries.
    Combines text, images, and audio into unified context.
    """
    
    def __init__(self):
        self.image_analyzer = ImageAnalyzer()
        self.audio_processor = AudioProcessor()
        self._context_items: List[Dict] = []
    
    def add_image(self, image_path: str, description: str = "") -> bool:
        """Add image to context."""
        if not self.image_analyzer.is_supported(image_path):
            return False
        
        extracted = self.image_analyzer.extract_text(image_path)
        info = self.image_analyzer.get_image_info(image_path)
        
        self._context_items.append({
            "type": "image",
            "path": image_path,
            "description": description or "Image",
            "extracted_text": extracted,
            "metadata": info
        })
        return True
    
    def add_audio(self, audio_path: str, transcribe: bool = True) -> bool:
        """Add audio to context."""
        if not self.audio_processor.is_supported(audio_path):
            return False
        
        transcript = ""
        if transcribe:
            transcript = self.audio_processor.transcribe(audio_path)
        
        self._context_items.append({
            "type": "audio",
            "path": audio_path,
            "transcript": transcript,
            "metadata": self.audio_processor.get_audio_info(audio_path)
        })
        return True
    
    def add_text(self, text: str, label: str = "text") -> bool:
        """Add text to context."""
        self._context_items.append({
            "type": "text",
            "content": text,
            "label": label
        })
        return True
    
    def build_prompt(self, base_query: str) -> str:
        """Build LLM prompt incorporating multimodal context."""
        parts = [base_query, "\n\n--- Context ---\n"]
        
        for item in self._context_items:
            if item["type"] == "text":
                parts.append(f"[{item['label']}]: {item['content']}\n")
            elif item["type"] == "image":
                parts.append(f"[Image]: {item['description']}")
                if item.get("extracted_text"):
                    parts.append(f"\n  Text in image: {item['extracted_text'][:200]}")
                parts.append("\n")
            elif item["type"] == "audio":
                parts.append(f"[Audio transcript]: {item.get('transcript', '[not transcribed]')}\n")
        
        return "".join(parts)
    
    def clear(self):
        """Clear context."""
        self._context_items.clear()
    
    def get_summary(self) -> Dict[str, int]:
        """Get context summary."""
        counts = {"images": 0, "audio": 0, "text": 0}
        for item in self._context_items:
            if item["type"] == "image":
                counts["images"] += 1
            elif item["type"] == "audio":
                counts["audio"] += 1
            else:
                counts["text"] += 1
        return counts


class LongTermMemory:
    """
    Long-term memory storage for multimodal content.
    Uses vector storage for semantic search.
    """
    
    def __init__(self, db_path: str = "data/memory.db"):
        self.db_path = db_path
        self._memories: List[Dict] = []
    
    def store(self, content: str, content_type: str = "text",
              metadata: Dict = None, embedding: List[float] = None) -> str:
        """
        Store content in long-term memory.
        
        Returns:
            Memory ID
        """
        import uuid
        from datetime import datetime
        
        memory_id = str(uuid.uuid4())[:8]
        
        self._memories.append({
            "id": memory_id,
            "content": content,
            "type": content_type,
            "metadata": metadata or {},
            "embedding": embedding,
            "created_at": datetime.now().isoformat()
        })
        
        return memory_id
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search memories by content.
        Simple keyword matching (vector search requires ChromaDB).
        """
        query_lower = query.lower()
        scored = []
        
        for mem in self._memories:
            content = mem.get("content", "").lower()
            score = sum(1 for word in query_lower.split() if word in content)
            if score > 0:
                scored.append((mem, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return [m for m, s in scored[:top_k]]
    
    def get(self, memory_id: str) -> Optional[Dict]:
        """Get memory by ID."""
        for mem in self._memories:
            if mem.get("id") == memory_id:
                return mem
        return None
    
    def delete(self, memory_id: str) -> bool:
        """Delete memory by ID."""
        for i, mem in enumerate(self._memories):
            if mem.get("id") == memory_id:
                del self._memories[i]
                return True
        return False
    
    def clear(self):
        """Clear all memories."""
        self._memories.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics."""
        types = {}
        for mem in self._memories:
            t = mem.get("type", "unknown")
            types[t] = types.get(t, 0) + 1
        
        return {
            "total_memories": len(self._memories),
            "types": types
        }


GLOBAL_IMAGE_ANALYZER: Optional[ImageAnalyzer] = None
GLOBAL_AUDIO_PROCESSOR: Optional[AudioProcessor] = None
GLOBAL_MULTIMODAL_CONTEXT: Optional[MultimodalContext] = None


def get_image_analyzer() -> ImageAnalyzer:
    """Get global image analyzer."""
    global GLOBAL_IMAGE_ANALYZER
    if GLOBAL_IMAGE_ANALYZER is None:
        GLOBAL_IMAGE_ANALYZER = ImageAnalyzer()
    return GLOBAL_IMAGE_ANALYZER


def get_audio_processor() -> AudioProcessor:
    """Get global audio processor."""
    global GLOBAL_AUDIO_PROCESSOR
    if GLOBAL_AUDIO_PROCESSOR is None:
        GLOBAL_AUDIO_PROCESSOR = AudioProcessor()
    return GLOBAL_AUDIO_PROCESSOR


def get_multimodal_context() -> MultimodalContext:
    """Get global multimodal context."""
    global GLOBAL_MULTIMODAL_CONTEXT
    if GLOBAL_MULTIMODAL_CONTEXT is None:
        GLOBAL_MULTIMODAL_CONTEXT = MultimodalContext()
    return GLOBAL_MULTIMODAL_CONTEXT
