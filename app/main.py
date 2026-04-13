"""Main FastAPI application"""
from fastapi import FastAPI, WebSocket, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
import cv2
import asyncio
import json
from typing import Optional
from app.core.logger import logger
from app.core.config import settings
from app.core.detection_engine import DetectionEngine
from app.services.audio_service import audio_service
from app.services.scene_analyzer import scene_analyzer
import io
import time
import base64
import threading

class AccessViewApp:
    """Main application class"""
    
    def __init__(self):
        self.app = FastAPI(
            title=settings.app_name,
            version=settings.app_version,
            description="Advanced AI-powered visual assistance system"
        )
        
        self.detection_engine = DetectionEngine()
        self.video_capture = None
        self.is_running = False
        self.current_frame = None
        self.detection_thread = None
        
        self._setup_middleware()
        self._setup_routes()
        self._setup_websockets()
    
    def _setup_middleware(self):
        """Setup CORS and other middleware"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def _setup_routes(self):
        """Setup HTTP routes"""
        
        @self.app.get("/")
        async def root():
            """Root endpoint"""
            return {"name": settings.app_name, "version": settings.app_version}
        
        @self.app.get("/health")
        async def health():
            """Health check"""
            return {
                "status": "healthy",
                "running": self.is_running,
                "model": settings.yolo_model
            }
        
        @self.app.post("/start")
        async def start_detection():
            """Start video capture and detection"""
            try:
                if not self.is_running:
                    self.video_capture = cv2.VideoCapture(settings.video_source)
                    self.is_running = True
                    # Start detection in background thread
                    self.detection_thread = threading.Thread(target=self._detection_loop)
                    self.detection_thread.start()
                    logger.info("Detection started")
                return {"status": "started"}
            except Exception as e:
                logger.error(f"Failed to start: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.post("/stop")
        async def stop_detection():
            """Stop video capture and detection"""
            try:
                self.is_running = False
                if self.video_capture:
                    self.video_capture.release()
                logger.info("Detection stopped")
                return {"status": "stopped"}
            except Exception as e:
                logger.error(f"Failed to stop: {e}")
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/frame")
        async def get_current_frame():
            """Get current frame as JPEG"""
            if self.current_frame is None:
                raise HTTPException(status_code=204, detail="No frame available")
            
            _, buffer = cv2.imencode('.jpg', self.current_frame)
            return StreamingResponse(
                io.BytesIO(buffer.tobytes()),
                media_type="image/jpeg"
            )
        
        @self.app.get("/settings")
        async def get_settings():
            """Get current settings"""
            return {
                "model": settings.yolo_model,
                "confidence": settings.yolo_confidence,
                "language": settings.tts_language,
                "tts_provider": settings.tts_provider,
                "tracking": settings.enable_object_tracking,
                "scene_analysis": settings.enable_scene_context
            }
        
        @self.app.put("/settings")
        async def update_settings(
            confidence: Optional[float] = None,
            language: Optional[str] = None,
            tts_provider: Optional[str] = None
        ):
            """Update settings"""
            if confidence:
                settings.yolo_confidence = max(0, min(1, confidence))
            if language:
                audio_service.set_language(language)
            if tts_provider:
                settings.tts_provider = tts_provider
            
            return {"status": "updated"}
        
        @self.app.get("/stats")
        async def get_stats():
            """Get detection statistics"""
            if not self.detection_engine.last_detections:
                return {"detections": 0, "classes": []}
            
            detections = self.detection_engine.last_detections
            class_counts = {}
            for det in detections:
                class_counts[det.class_name] = class_counts.get(det.class_name, 0) + 1
            
            return {
                "total_detections": len(detections),
                "class_counts": class_counts,
                "tracked_objects": len(self.detection_engine.tracked_objects)
            }
    
    def _setup_websockets(self):
        """Setup WebSocket handlers"""
        
        @self.app.websocket("/ws/stream")
        async def websocket_stream(websocket: WebSocket):
            """WebSocket endpoint for real-time frame streaming"""
            await websocket.accept()
            logger.info("WebSocket client connected")
            
            try:
                while self.is_running:
                    if self.current_frame is not None:
                        _, buffer = cv2.imencode('.jpg', self.current_frame)
                        frame_data = base64.b64encode(buffer.tobytes()).decode()
                        
                        await websocket.send_json({
                            "type": "frame",
                            "data": frame_data,
                            "timestamp": time.time()
                        })
                    
                    await asyncio.sleep(0.03)  # ~30 FPS
            
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
            finally:
                await websocket.close()
                logger.info("WebSocket client disconnected")
        
        @self.app.websocket("/ws/detections")
        async def websocket_detections(websocket: WebSocket):
            """WebSocket endpoint for detection events"""
            await websocket.accept()
            logger.info("Detection WebSocket client connected")
            
            try:
                while self.is_running:
                    if self.detection_engine.last_detections:
                        detections = self.detection_engine.last_detections
                        
                        data = {
                            "type": "detections",
                            "count": len(detections),
                            "objects": [
                                {
                                    "name": d.class_name,
                                    "confidence": round(d.confidence, 3),
                                    "bbox": d.bbox,
                                    "id": d.detection_id
                                }
                                for d in detections
                            ],
                            "timestamp": time.time()
                        }
                        
                        await websocket.send_json(data)
                    
                    await asyncio.sleep(0.05)
            
            except Exception as e:
                logger.error(f"Detection WebSocket error: {e}")
            finally:
                await websocket.close()
    
    def _detection_loop(self):
        """Background detection loop"""
        frame_count = 0
        last_announcement_time = time.time()
        announcement_interval = 5  # seconds
        
        while self.is_running:
            try:
                ret, frame = self.video_capture.read()
                if not ret:
                    continue
                
                # Resize frame
                frame = cv2.resize(frame, (settings.frame_width, settings.frame_height))
                
                # Run detection
                detections = self.detection_engine.detect(frame)
                
                # Draw detections
                frame = self.detection_engine.draw_detections(frame, detections)
                
                # Scene analysis
                if settings.enable_scene_context and detections:
                    analysis = scene_analyzer.analyze(detections, frame.shape)
                
                # Periodic announcements
                current_time = time.time()
                if current_time - last_announcement_time > announcement_interval and detections:
                    description = self.detection_engine.get_scene_description(detections, frame)
                    asyncio.run_coroutine_threadsafe(
                        audio_service.speak(description),
                        asyncio.get_event_loop()
                    )
                    last_announcement_time = current_time
                
                self.current_frame = frame.copy()
                frame_count += 1
                
                # FPS throttling
                time.sleep(1 / settings.max_fps)
            
            except Exception as e:
                logger.error(f"Detection loop error: {e}")
                time.sleep(1)
    
    def get_app(self):
        """Return FastAPI application"""
        return self.app

# Create application instance
accessview_app = AccessViewApp()
app = accessview_app.get_app()
