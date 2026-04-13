"""Configuration management for AccessView"""
from pydantic_settings import BaseSettings
from typing import Optional, List
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "AccessView"
    app_version: str = "2.0.0"
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    
    # Vision Models
    yolo_model: str = "yolov8m"  # nano, small, medium, large, xlarge
    yolo_confidence: float = 0.5
    yolo_iou: float = 0.45
    enable_pose_detection: bool = True
    enable_text_detection: bool = True
    enable_object_tracking: bool = True
    max_tracked_objects: int = 50
    
    # Video Settings
    video_source: int = 0  # 0 for webcam
    frame_width: int = 1280
    frame_height: int = 720
    fps: int = 30
    max_fps: int = 30
    
    # Audio/TTS
    tts_provider: str = "gtts"  # gtts, elevenlabs, azure, google_cloud
    tts_language: str = "en"
    tts_speed: float = 1.0
    audio_cooldown: float = 2.0  # seconds between same announcements
    enable_audio: bool = True
    
    # Processing
    enable_caching: bool = True
    cache_ttl: int = 300  # 5 minutes
    batch_size: int = 1
    thread_pool_size: int = 4
    
    # Scene Understanding
    enable_scene_context: bool = True
    enable_spatial_awareness: bool = True
    enable_activity_detection: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = "accessview.log"
    
    # Database
    db_url: Optional[str] = "sqlite:///./accessview.db"
    
    # Security
    api_key_enabled: bool = False
    cors_origins: List[str] = ["*"]
    
    # Performance
    use_gpu: bool = True
    gpu_id: int = 0
    
    # API Keys (optional)
    elevenlabs_api_key: Optional[str] = None
    azure_tts_key: Optional[str] = None
    google_cloud_key: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        
settings = Settings()
