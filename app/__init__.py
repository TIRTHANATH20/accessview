"""Application initialization and startup"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.core.logger import logger
from app.core.config import settings
from app.core.models_loader import model_manager

def startup():
    """Startup sequence"""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"YOLO Model: {settings.yolo_model}")
    logger.info(f"TTS Provider: {settings.tts_provider}")
    
    # Pre-load models
    try:
        logger.info("Pre-loading detection model...")
        model_manager.load_detection_model()
        logger.info("✓ Detection model loaded")
    except Exception as e:
        logger.error(f"Failed to load detection model: {e}")
        raise

def shutdown():
    """Cleanup on shutdown"""
    logger.info("Shutting down...")
    model_manager.unload_all()
    logger.info("✓ Shutdown complete")

if __name__ == "__main__":
    startup()
