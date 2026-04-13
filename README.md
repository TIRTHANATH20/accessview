# AccessView v2.0

## Advanced AI-Powered Visual Assistance System

<p align="center">
  <strong>A cutting-edge real-time object detection platform with voice assistance for accessibility</strong>
</p>

---

## 🌟 Key Features

### 🎯 Advanced Detection

- **Multi-Model Architecture**: YOLOv8 (nano to xlarge) for flexible accuracy/performance tradeoff
- **Real-Time Object Tracking**: Centroid-based tracking for persistent object identification
- **Pose Detection**: Optional pose estimation for activity recognition
- **Text Detection & OCR**: Extract and read text from scenes
- **Confidence Tuning**: Adjustable detection thresholds for fine-grained control

### 🎙️ Intelligent Audio

- **Multiple TTS Providers**:
  - Google Text-to-Speech (free, multilingual)
  - ElevenLabs (premium quality, natural voices)
  - Azure TTS (enterprise-grade)
  - Google Cloud Speech (advanced)
- **20+ Language Support**: Hindi, English, Spanish, French, German, and more
- **Intelligent Cooldown System**: Avoid audio spam with configurable announcement intervals
- **Scene-Aware Descriptions**: Context-aware natural language generation

### 🧠 Scene Understanding

- **Spatial Analysis**: Understand object distribution (regions, focus areas, density)
- **Context Detection**: Recognize indoor/outdoor spaces, crowd presence
- **Activity Recognition**: Detect activity levels from scene composition
- **Density Analysis**: Sparse/moderate/dense/critical density levels

### 🚀 Performance Optimized

- **GPU Support**: CUDA optimization with configurable GPU selection
- **Model Caching**: Efficient model loading and reuse
- **Batch Processing**: Ready for scaling
- **Asynchronous Architecture**: Non-blocking frame processing
- **Edge Deployment**: Support for low-power devices with nano models

### 💻 Modern Tech Stack

- **FastAPI Backend**: Fast, modern Python web framework
- **WebSocket Streaming**: Real-time frame and detection feeds
- **Responsive UI**: Mobile-friendly web interface
- **RESTful APIs**: Complete API for automation
- **Docker Ready**: Container deployment with docker-compose

### 📊 Developer Features

- **Comprehensive Logging**: Structured logging with rotation
- **Performance Monitoring**: Detection stats and metrics
- **Configuration Management**: Environment-based settings
- **Unit Testing Ready**: Modular architecture for easy testing
- **Production-Grade Security**: CORS, authentication support

---

## 📋 System Requirements

### Minimum

- **OS**: Linux, macOS, Windows 10+
- **Python**: 3.10+
- **RAM**: 4GB
- **CPU**: Dual-core (quad-core recommended)
- **Webcam**: USB or built-in

### Recommended

- **GPU**: NVIDIA CUDA (RTX 3060 or higher)
- **RAM**: 8GB+
- **SSD**: 20GB free space
- **Network**: 10 Mbps for remote deployment

---

## 🚀 Installation

### Option 1: Direct Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/accessview.git
cd accessview

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your configuration
```

### Option 2: Docker Deployment

```bash
# Build and run with docker-compose
docker-compose up -d

# Access at http://localhost:8000
```

---

## 📖 Usage

### Start Application

```bash
# Direct run
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# With gunicorn (production)
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Web Interface

1. Open `http://localhost:8000` in your browser
2. Click **Start** to begin detection
3. Adjust settings as needed:
   - **Confidence**: Filter low-confidence detections
   - **Language**: Select voice language
   - **TTS Provider**: Choose audio provider
   - **Tracking**: Enable/disable object tracking
   - **Scene Analysis**: Toggle scene understanding

---

## 🔧 Configuration

### Environment Variables

```bash
# Model Configuration
YOLO_MODEL=yolov8m              # nano, small, medium, large, xlarge
YOLO_CONFIDENCE=0.5             # Detection confidence threshold
ENABLE_OBJECT_TRACKING=true     # Real-time tracking

# Audio Configuration
TTS_PROVIDER=gtts               # gtts, elevenlabs, azure
TTS_LANGUAGE=en                 # Language code (en, es, fr, hi, etc.)
AUDIO_COOLDOWN=2.0              # Seconds between announcements

# Performance
USE_GPU=true                    # Enable GPU acceleration
GPU_ID=0                        # GPU device ID
ENABLE_SCENE_CONTEXT=true       # Scene analysis
```

### Settings via API

```bash
# Update confidence
curl -X PUT http://localhost:8000/settings?confidence=0.7

# Change language
curl -X PUT http://localhost:8000/settings?language=es

# Change TTS provider
curl -X PUT http://localhost:8000/settings?tts_provider=elevenlabs
```

---

## 📡 API Endpoints

### REST API

| Endpoint    | Method | Description          |
| ----------- | ------ | -------------------- |
| `/`         | GET    | API info             |
| `/health`   | GET    | Health check         |
| `/start`    | POST   | Start detection      |
| `/stop`     | POST   | Stop detection       |
| `/frame`    | GET    | Current frame (JPEG) |
| `/stats`    | GET    | Detection statistics |
| `/settings` | GET    | Current settings     |
| `/settings` | PUT    | Update settings      |

### WebSocket Endpoints

| Endpoint         | Description                             |
| ---------------- | --------------------------------------- |
| `/ws/stream`     | Real-time frame streaming (base64 JPEG) |
| `/ws/detections` | Real-time detection events              |

### Example Usage

```bash
# Start detection
curl -X POST http://localhost:8000/start

# Get current frame
curl -X GET http://localhost:8000/frame > frame.jpg

# Get statistics
curl -X GET http://localhost:8000/stats | jq

# Stop detection
curl -X POST http://localhost:8000/stop
```

---

## 🎓 Advanced Features

### 1. Multi-Language Support

```python
# Change language via API
settings.tts_language = "hi"  # Hindi
settings.tts_language = "es"  # Spanish
settings.tts_language = "fr"  # French
```

### 2. Premium Audio Quality

```bash
# Use ElevenLabs for natural voices
export ELEVENLABS_API_KEY="your_api_key"
# Set in .env: TTS_PROVIDER=elevenlabs
```

### 3. Custom Model Selection

```bash
# Use larger model for better accuracy
YOLO_MODEL=yolov8l  # Large (76.8 MB)
YOLO_MODEL=yolov8x  # Extra Large (168 MB)

# Or smaller for faster processing
YOLO_MODEL=yolov8n  # Nano (3.2 MB)
```

### 4. Real-Time Analytics

```python
# WebSocket connection
let ws = new WebSocket("ws://localhost:8000/ws/detections");
ws.onmessage = (event) => {
    let data = JSON.parse(event.data);
    console.log("Detected:", data.objects);
};
```

---

## 🏗️ Architecture

```
accessview/
├── app/
│   ├── core/
│   │   ├── config.py           # Configuration management
│   │   ├── logger.py           # Logging setup
│   │   ├── models_loader.py    # ML model management
│   │   └── detection_engine.py # Detection logic
│   ├── services/
│   │   ├── audio_service.py    # TTS/audio service
│   │   └── scene_analyzer.py   # Scene understanding
│   └── main.py                 # FastAPI application
├── frontend/
│   ├── templates/
│   │   └── index.html          # Web UI
│   └── static/
│       ├── css/style.css       # Styling
│       └── js/                 # JavaScript
├── config/                     # Configuration files
├── tests/                      # Unit tests
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container image
├── docker-compose.yml          # Container orchestration
└── README.md                   # This file
```

---

## 🧪 Testing

```bash
# Run unit tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=app

# Continuous testing
pytest-watch tests/
```

---

## 📊 Performance Metrics

### Detection Speed (Per Frame)

- **YOLOv8n**: ~8ms (GPU), 40ms (CPU)
- **YOLOv8m**: ~20ms (GPU), 120ms (CPU)
- **YOLOv8l**: ~40ms (GPU), 250ms (CPU)

### Memory Usage

- **YOLOv8n**: 500MB (with framework)
- **YOLOv8m**: 1.2GB
- **YOLOv8l**: 2.5GB

### Throughput

- **GPU (RTX 3060)**: 60+ FPS at 1280x720
- **CPU (i7-11700K)**: 15-25 FPS at 1280x720

---

## 🐛 Troubleshooting

### No detections appearing

- Check webcam permissions
- Increase `YOLO_CONFIDENCE` threshold
- Ensure adequate lighting

### Audio issues

- Install required TTS dependencies: `pip install gtts pydub`
- Check speaker volume
- Verify TTS provider API keys

### GPU not detected

- Install CUDA: https://developer.nvidia.com/cuda-downloads
- Verify PyTorch CUDA support: `python -c "import torch; print(torch.cuda.is_available())"`
- Reduce model size or use CPU

### High latency

- Use smaller model (nano/small)
- Reduce frame resolution (`FRAME_WIDTH`, `FRAME_HEIGHT`)
- Enable GPU acceleration
- Check system resources (CPU, RAM)

---

## 📚 Documentation

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc
- **Examples**: See `examples/` directory
- **FAQ**: Check `docs/FAQ.md`

---

## 🤝 Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the `LICENSE` file for details.

---

## 🙏 Acknowledgments

- **YOLOv8**: Ultralytics for excellent object detection models
- **FastAPI**: Modern Python web framework
- **OpenCV**: Computer vision library
- **Original AccessView**: Foundation inspiration

---

## 📞 Support

- **Issues**: GitHub Issues
- **Email**: support@accessview.dev
- **Discord**: Join our community server
- **Documentation**: https://docs.accessview.dev

---

## 🎯 Roadmap

- [ ] Mobile app (iOS/Android)
- [ ] Cloud deployment (AWS/GCP)
- [ ] Real-time multi-user support
- [ ] Advanced gesture recognition
- [ ] Activity classification
- [ ] Anomaly detection
- [ ] Custom model training UI
- [ ] Analytics dashboard

---

**Built with ❤️ for accessibility and inclusion**
