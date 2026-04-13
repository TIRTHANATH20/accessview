"""API Usage Examples"""

## Example 1: Basic Detection

```bash
# Start detection
curl -X POST http://localhost:8000/start

# Get statistics
curl -X GET http://localhost:8000/stats | jq

# Get current frame
curl -X GET http://localhost:8000/frame > frame.jpg

# Stop detection
curl -X POST http://localhost:8000/stop
```

## Example 2: Configuration

```bash
# Update confidence threshold
curl -X PUT "http://localhost:8000/settings?confidence=0.7"

# Change language
curl -X PUT "http://localhost:8000/settings?language=hi"

# Change TTS provider
curl -X PUT "http://localhost:8000/settings?tts_provider=elevenlabs"
```

## Example 3: WebSocket Streaming (JavaScript)

```javascript
// Connect to frame stream
const ws = new WebSocket("ws://localhost:8000/ws/stream");

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === "frame") {
    // Display frame
    document.getElementById("video").src =
      `data:image/jpeg;base64,${data.data}`;
  }
};
```

## Example 4: WebSocket Detection Events

```javascript
// Connect to detection stream
const wsDetections = new WebSocket("ws://localhost:8000/ws/detections");

wsDetections.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`Detected ${data.count} objects:`);
  data.objects.forEach((obj) => {
    console.log(`- ${obj.name}: ${(obj.confidence * 100).toFixed(1)}%`);
  });
};
```

## Example 5: Python Client

```python
import requests
import time

API_URL = "http://localhost:8000"

# Start detection
response = requests.post(f"{API_URL}/start")
print(response.json())

# Monitor for 10 seconds
for _ in range(10):
    stats = requests.get(f"{API_URL}/stats").json()
    print(f"Detections: {stats['total_detections']}")
    print(f"Classes: {stats['class_counts']}")
    time.sleep(1)

# Stop detection
requests.post(f"{API_URL}/stop")
```

## Example 6: Change Model Size

```bash
# Edit .env
YOLO_MODEL=yolov8l  # Use larger model for better accuracy

# Restart application to take effect
```

## Example 7: Use Premium Audio (ElevenLabs)

```bash
# Set API key in .env
ELEVENLABS_API_KEY="your_api_key_here"
TTS_PROVIDER=elevenlabs

# Restart application
```

## Example 8: Docker Deployment

```bash
# Build image
docker build -t netra-sakhi:latest .

# Run container
docker run -p 8000:8000 --device /dev/video0 netra-sakhi:latest

# Or use docker-compose
docker-compose up -d

# View logs
docker-compose logs -f
```

## Example 9: Enable GPU Acceleration

```bash
# In .env
USE_GPU=true
GPU_ID=0

# Verify GPU is being used
python -c "import torch; print(torch.cuda.is_available())"
```

## Example 10: Scene Analysis

```python
import requests
import json

API_URL = "http://localhost:8000"

# Get stats with scene info
stats = requests.get(f"{API_URL}/stats").json()

# In your JavaScript code, the detection feed shows:
# - Objects in frame
# - Confidence scores
# - Spatial distribution
# - Activity level
```
