"""Scene understanding and context-aware analysis"""
from typing import Dict, List
from app.core.logger import logger
from app.core.detection_engine import Detection
import numpy as np

class SceneAnalyzer:
    """Analyze scene for context and spatial relationships"""
    
    def __init__(self):
        self.scene_history = []
        self.max_history = 30  # Keep last 30 frames
    
    def analyze(self, detections: List[Detection], frame_shape: tuple) -> Dict:
        """Analyze scene and return contextual information"""
        
        height, width = frame_shape[:2]
        
        # Spatial analysis
        spatial_info = self._analyze_spatial_layout(detections, width, height)
        
        # Density analysis
        density_info = self._analyze_density(detections, width, height)
        
        # Context detection
        context = self._detect_context(detections)
        
        # Activity analysis
        activity = self._analyze_activity(detections)
        
        # Store for history
        self.scene_history.append({
            'detections': len(detections),
            'classes': [d.class_name for d in detections],
            'spatial': spatial_info
        })
        
        if len(self.scene_history) > self.max_history:
            self.scene_history.pop(0)
        
        return {
            'spatial': spatial_info,
            'density': density_info,
            'context': context,
            'activity': activity,
            'object_count': len(detections)
        }
    
    def _analyze_spatial_layout(self, detections: List[Detection], width: int, height: int) -> Dict:
        """Analyze spatial distribution of objects"""
        
        if not detections:
            return {'layout': 'empty'}
        
        # Divide frame into regions
        regions = {
            'top': [],
            'middle': [],
            'bottom': [],
            'left': [],
            'right': [],
            'center': []
        }
        
        for det in detections:
            cy = det.centroid[1]
            cx = det.centroid[0]
            
            # Vertical regions
            if cy < height * 0.33:
                regions['top'].append(det.class_name)
            elif cy > height * 0.66:
                regions['bottom'].append(det.class_name)
            else:
                regions['middle'].append(det.class_name)
            
            # Horizontal regions
            if cx < width * 0.33:
                regions['left'].append(det.class_name)
            elif cx > width * 0.66:
                regions['right'].append(det.class_name)
            else:
                regions['center'].append(det.class_name)
        
        # Determine predominant layout
        occupied_regions = [k for k, v in regions.items() if v]
        
        return {
            'layout': 'scattered',
            'regions': occupied_regions,
            'focus_area': self._get_focus_area(detections, width, height)
        }
    
    def _get_focus_area(self, detections: List[Detection], width: int, height: int) -> str:
        """Get where most objects are concentrated"""
        
        if not detections:
            return 'unknown'
        
        centroid_x = np.mean([d.centroid[0] for d in detections])
        centroid_y = np.mean([d.centroid[1] for d in detections])
        
        if centroid_x < width * 0.33:
            x_region = 'left'
        elif centroid_x > width * 0.66:
            x_region = 'right'
        else:
            x_region = 'center'
        
        if centroid_y < height * 0.33:
            y_region = 'top'
        elif centroid_y > height * 0.66:
            y_region = 'bottom'
        else:
            y_region = 'middle'
        
        return f"{y_region}_{x_region}"
    
    def _analyze_density(self, detections: List[Detection], width: int, height: int) -> Dict:
        """Analyze object density"""
        
        frame_area = width * height
        object_area = sum(d.area for d in detections)
        density = object_area / frame_area if frame_area > 0 else 0
        
        if density < 0.05:
            density_level = 'sparse'
        elif density < 0.15:
            density_level = 'moderate'
        elif density < 0.3:
            density_level = 'dense'
        else:
            density_level = 'very_dense'
        
        return {
            'level': density_level,
            'ratio': round(density, 3),
            'object_count': len(detections)
        }
    
    def _detect_context(self, detections: List[Detection]) -> List[str]:
        """Detect context from objects present"""
        
        class_names = [d.class_name.lower() for d in detections]
        contexts = []
        
        # Define context patterns
        indoor_objects = {'chair', 'table', 'desk', 'laptop', 'monitor', 'book'}
        outdoor_objects = {'car', 'bicycle', 'tree', 'plant', 'grass', 'sky'}
        people_related = {'person', 'face', 'hand'}
        
        if any(obj in indoor_objects for obj in class_names):
            contexts.append('indoor_space')
        if any(obj in outdoor_objects for obj in class_names):
            contexts.append('outdoor_space')
        if any(obj in people_related for obj in class_names):
            contexts.append('with_people')
        
        return contexts
    
    def _analyze_activity(self, detections: List[Detection]) -> str:
        """Analyze scene activity level"""
        
        if len(detections) == 0:
            return 'no_activity'
        elif len(detections) < 3:
            return 'low_activity'
        elif len(detections) < 10:
            return 'medium_activity'
        else:
            return 'high_activity'
    
    def get_human_readable_description(self, analysis: Dict) -> str:
        """Convert analysis to natural language"""
        
        parts = []
        
        # Density
        density = analysis['density']['level']
        object_count = analysis['object_count']
        
        if density == 'sparse':
            parts.append(f"Sparse environment with {object_count} object(s)")
        elif density == 'moderate':
            parts.append(f"Moderate scene with {object_count} objects")
        elif density == 'dense':
            parts.append(f"Busy scene containing {object_count} objects")
        else:
            parts.append(f"Very crowded with {object_count} objects")
        
        # Context
        if analysis['context']:
            parts.append(f"Detected context: {', '.join(analysis['context'])}")
        
        # Focus area
        parts.append(f"Focus area: {analysis['spatial']['focus_area']}")
        
        return ". ".join(parts)

# Global scene analyzer
scene_analyzer = SceneAnalyzer()
