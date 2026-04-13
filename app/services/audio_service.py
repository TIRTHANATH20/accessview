"""Advanced audio and text-to-speech service"""
import asyncio
import queue
from typing import Optional
from abc import ABC, abstractmethod
from app.core.logger import logger
from app.core.config import settings
import io
import os

class TTSProvider(ABC):
    """Base TTS provider"""
    
    @abstractmethod
    async def speak(self, text: str, language: str = None) -> bytes:
        """Convert text to speech and return audio bytes"""
        pass

class GoogleTTSProvider(TTSProvider):
    """Google Text-to-Speech provider"""
    
    async def speak(self, text: str, language: str = None) -> bytes:
        try:
            from gtts import gTTS
            lang = language or settings.tts_language
            tts = gTTS(text=text, lang=lang, slow=False)
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            return audio_buffer.read()
        except Exception as e:
            logger.error(f"Google TTS error: {e}")
            return b""

class ElevenLabsTTSProvider(TTSProvider):
    """ElevenLabs TTS provider (premium quality)"""
    
    async def speak(self, text: str, language: str = None) -> bytes:
        try:
            import requests
            
            if not settings.elevenlabs_api_key:
                logger.warning("ElevenLabs API key not configured")
                return b""
            
            url = f"https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
            headers = {"xi-api-key": settings.elevenlabs_api_key}
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}
            }
            
            response = requests.post(url, json=data, headers=headers)
            if response.status_code == 200:
                return response.content
            else:
                logger.error(f"ElevenLabs error: {response.status_code}")
                return b""
        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {e}")
            return b""

class AudioService:
    """Main audio/TTS service"""
    
    def __init__(self):
        self.provider = self._init_provider()
        self.audio_queue = queue.Queue()
        self.last_spoken = {}
        self.cooldown_map = {}
    
    def _init_provider(self) -> TTSProvider:
        """Initialize TTS provider"""
        provider_name = settings.tts_provider.lower()
        
        if provider_name == "elevenlabs":
            logger.info("Using ElevenLabs TTS")
            return ElevenLabsTTSProvider()
        else:
            logger.info("Using Google TTS")
            return GoogleTTSProvider()
    
    async def speak(self, text: str, language: str = None, force: bool = False) -> bool:
        """Speak text with cooldown management"""
        
        if not settings.enable_audio:
            logger.debug("Audio disabled")
            return False
        
        # Check cooldown
        if not force and not self._check_cooldown(text):
            return False
        
        try:
            import time
            logger.debug(f"Speaking: {text}")
            
            audio_bytes = await self.provider.speak(text, language)
            
            if audio_bytes:
                # Queue for playback or stream
                self.audio_queue.put(audio_bytes)
                self.last_spoken[text] = time.time()
                logger.info(f"Queued audio: {text}")
                return True
            return False
        
        except Exception as e:
            logger.error(f"Speech error: {e}")
            return False
    
    def _check_cooldown(self, text: str) -> bool:
        """Check if enough time has passed since last speaking"""
        import time
        now = time.time()
        last_time = self.last_spoken.get(text, 0)
        
        if now - last_time < settings.audio_cooldown:
            return False
        return True
    
    def get_queued_audio(self) -> Optional[bytes]:
        """Get next audio from queue (non-blocking)"""
        try:
            return self.audio_queue.get_nowait()
        except queue.Empty:
            return None
    
    def clear_queue(self):
        """Clear audio queue"""
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
    
    def set_language(self, language: str):
        """Set TTS language"""
        settings.tts_language = language
        logger.info(f"TTS language set to: {language}")
    
    def set_speed(self, speed: float):
        """Set TTS speed (0.5 - 2.0)"""
        if 0.5 <= speed <= 2.0:
            settings.tts_speed = speed
            logger.info(f"TTS speed set to: {speed}")
        else:
            logger.warning(f"Invalid speed: {speed}")

# Global audio service
audio_service = AudioService()
