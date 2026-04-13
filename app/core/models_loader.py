"""Model loading and caching"""
from ultralytics import YOLO
import torch
from typing import Optional
from app.core.logger import logger
from app.core.config import settings
import os

class ModelManager:
    """Manages ML model lifecycle"""
    
    def __init__(self):
        self.models = {}
        self.device = self._setup_device()
    
    def _setup_device(self) -> str:
        """Setup computation device"""
        if settings.use_gpu and torch.cuda.is_available():
            device = f"cuda:{settings.gpu_id}"
            logger.info(f"Using GPU: {device}")
            return device
        else:
            logger.info("Using CPU")
            return "cpu"
    
    def load_detection_model(self, model_size: str = None) -> YOLO:
        """Load YOLOv8 object detection model"""
        model_size = model_size or settings.yolo_model
        model_name = f"yolov8{model_size[0]}"
        
        if model_name in self.models:
            logger.debug(f"Using cached model: {model_name}")
            return self.models[model_name]
        
        try:
            logger.info(f"Loading YOLOv8 model: {model_name}")
            model = YOLO(f"{model_name}.pt")
            model.to(self.device)
            self.models[model_name] = model
            return model
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            raise
    
    def load_pose_model(self) -> Optional[YOLO]:
        """Load pose detection model"""
        if not settings.enable_pose_detection:
            return None
        
        try:
            model_name = "yolov8m-pose"
            if model_name in self.models:
                return self.models[model_name]
            
            logger.info("Loading pose detection model")
            model = YOLO(f"{model_name}.pt")
            model.to(self.device)
            self.models[model_name] = model
            return model
        except Exception as e:
            logger.warning(f"Pose detection unavailable: {e}")
            return None
    
    def load_ocr_model(self) -> Optional:
        """Load OCR model for text detection"""
        if not settings.enable_text_detection:
            return None
        
        try:
            import pytesseract
            logger.info("OCR model initialized (pytesseract)")
            return pytesseract
        except ImportError:
            logger.warning("pytesseract not available. Install: pip install pytesseract")
            return None
    
    def unload_model(self, model_name: str):
        """Unload and cleanup model"""
        if model_name in self.models:
            del self.models[model_name]
            torch.cuda.empty_cache()
            logger.info(f"Unloaded model: {model_name}")
    
    def unload_all(self):
        """Unload all models"""
        for model_name in list(self.models.keys()):
            self.unload_model(model_name)
        torch.cuda.empty_cache()
        logger.info("All models unloaded")

# Global model manager
model_manager = ModelManager()
