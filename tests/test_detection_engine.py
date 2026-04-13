"""Unit tests for detection engine"""
import pytest
import cv2
import numpy as np
from app.core.detection_engine import DetectionEngine

@pytest.fixture
def detection_engine():
    """Fixture for DetectionEngine"""
    return DetectionEngine()

@pytest.fixture
def dummy_frame():
    """Create a dummy frame for testing"""
    return np.zeros((720, 1280, 3), dtype=np.uint8)

class TestDetectionEngine:
    """Detection engine tests"""
    
    def test_init(self, detection_engine):
        """Test initialization"""
        assert detection_engine is not None
        assert detection_engine.model is not None
    
    def test_detect(self, detection_engine, dummy_frame):
        """Test detection"""
        detections = detection_engine.detect(dummy_frame)
        assert isinstance(detections, list)
    
    def test_draw_detections(self, detection_engine, dummy_frame):
        """Test drawing detections"""
        detections = detection_engine.detect(dummy_frame)
        frame_with_detections = detection_engine.draw_detections(dummy_frame, detections)
        assert frame_with_detections is not None
        assert frame_with_detections.shape == dummy_frame.shape

class TestSceneDescription:
    """Test scene description generation"""
    
    def test_empty_scene(self, detection_engine, dummy_frame):
        """Test description with no detections"""
        description = detection_engine.get_scene_description([], dummy_frame)
        assert "No objects" in description
