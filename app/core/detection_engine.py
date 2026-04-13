"""Advanced object detection engine"""
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from app.core.logger import logger
from app.core.config import settings
from app.core.models_loader import model_manager
import time

@dataclass
class Detection:
    """Detection result"""
    class_id: int
    class_name: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    centroid: Tuple[int, int]
    area: float
    timestamp: float = None
    detection_id: int = None  # For tracking

class DetectionEngine:
    """Advanced detection engine with tracking and scene understanding"""
    
    def __init__(self):
        self.model = model_manager.load_detection_model()
        self.pose_model = model_manager.load_pose_model()
        self.ocr_model = model_manager.load_ocr_model()
        self.detection_history = {}
        self.tracked_objects = {}
        self.frame_counter = 0
        self.last_detections = None
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """Run detection on frame"""
        self.frame_counter += 1
        
        try:
            results = self.model(
                frame,
                conf=settings.yolo_confidence,
                iou=settings.yolo_iou,
                verbose=False
            )
            
            detections = []
            for result in results:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    # Calculate centroid and area
                    cx = (x1 + x2) // 2
                    cy = (y1 + y2) // 2
                    area = (x2 - x1) * (y2 - y1)
                    
                    detection = Detection(
                        class_id=cls_id,
                        class_name=result.names[cls_id],
                        confidence=conf,
                        bbox=(x1, y1, x2, y2),
                        centroid=(cx, cy),
                        area=area,
                        timestamp=time.time()
                    )
                    detections.append(detection)
            
            # Track objects if enabled
            if settings.enable_object_tracking:
                detections = self._track_objects(detections)
            
            self.last_detections = detections
            return detections
        
        except Exception as e:
            logger.error(f"Detection error: {e}")
            return []
    
    def _track_objects(self, detections: List[Detection]) -> List[Detection]:
        """Simple centroid-based tracking"""
        MAX_DISTANCE = 50  # pixels
        
        tracked = []
        used_trackers = set()
        
        # Assign detections to existing tracks
        for detection in detections:
            best_tracker = None
            best_distance = MAX_DISTANCE
            
            for tracker_id, tracker_data in self.tracked_objects.items():
                if tracker_id in used_trackers:
                    continue
                
                last_centroid = tracker_data['centroid']
                distance = np.sqrt(
                    (detection.centroid[0] - last_centroid[0])**2 +
                    (detection.centroid[1] - last_centroid[1])**2
                )
                
                if distance < best_distance:
                    best_distance = distance
                    best_tracker = tracker_id
            
            if best_tracker:
                detection.detection_id = best_tracker
                self.tracked_objects[best_tracker]['centroid'] = detection.centroid
                self.tracked_objects[best_tracker]['frame_count'] += 1
                used_trackers.add(best_tracker)
            else:
                # New track
                new_id = max(self.tracked_objects.keys()) + 1 if self.tracked_objects else 0
                detection.detection_id = new_id
                self.tracked_objects[new_id] = {
                    'centroid': detection.centroid,
                    'frame_count': 1,
                    'class_name': detection.class_name
                }
            
            tracked.append(detection)
        
        # Remove old tracks
        self.tracked_objects = {
            k: v for k, v in self.tracked_objects.items()
            if v['frame_count'] >= 0  # Keep all for now
        }
        
        return tracked
    
    def get_scene_description(self, detections: List[Detection], frame: np.ndarray) -> str:
        """Generate natural language description of scene"""
        if not detections:
            return "No objects detected"
        
        # Group by class
        class_counts = {}
        for det in detections:
            class_counts[det.class_name] = class_counts.get(det.class_name, 0) + 1
        
        # Build description
        parts = []
        for class_name, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True):
            if count == 1:
                parts.append(f"a {class_name}")
            else:
                parts.append(f"{count} {class_name}s")
        
        return f"I see {', '.join(parts)}"
    
    def draw_detections(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        """Draw detection boxes and labels"""
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            
            # Draw box
            color = (0, 255, 0) if det.confidence > 0.7 else (0, 165, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{det.class_name} {det.confidence:.2f}"
            if det.detection_id is not None:
                label += f" [ID:{det.detection_id}]"
            
            cv2.putText(
                frame, label, (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2
            )
            
            # Draw centroid
            cv2.circle(frame, det.centroid, 3, (255, 0, 0), -1)
        
        return frame
