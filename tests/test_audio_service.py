"""Unit tests for audio service"""
import pytest
import asyncio
from app.services.audio_service import AudioService

@pytest.fixture
def audio_service():
    """Fixture for AudioService"""
    return AudioService()

class TestAudioService:
    """Audio service tests"""
    
    def test_init(self, audio_service):
        """Test initialization"""
        assert audio_service is not None
        assert audio_service.provider is not None
    
    def test_cooldown_check(self, audio_service):
        """Test cooldown mechanism"""
        # First call should pass
        assert audio_service._check_cooldown("test") == True
        
        # Immediate call should fail (within cooldown)
        assert audio_service._check_cooldown("test") == False
    
    def test_queue_operations(self, audio_service):
        """Test audio queue"""
        audio_service.audio_queue.put(b"test_audio")
        audio = audio_service.get_queued_audio()
        assert audio is not None
        
        # Queue should be empty
        assert audio_service.get_queued_audio() is None
    
    def test_clear_queue(self, audio_service):
        """Test queue clearing"""
        audio_service.audio_queue.put(b"test1")
        audio_service.audio_queue.put(b"test2")
        audio_service.clear_queue()
        
        assert audio_service.get_queued_audio() is None
