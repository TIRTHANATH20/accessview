"""
AccessView - DEPLOYMENT GUIDE
Advanced AI-Powered Visual Assistance System
"""

# Production Deployment Guide

## Local Deployment

### 1. Direct Python

```bash
# Setup
./start.sh

# Manual startup
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. With Gunicorn

```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  app.main:app
```

## Docker Deployment

### Single Container

```bash
docker build -t accessview:latest .
docker run -p 8000:8000 \
  --device /dev/video0 \
  -e YOLO_MODEL=yolov8m \
  accessview:latest
```

### Docker Compose

```bash
docker-compose up -d
docker-compose logs -f
docker-compose down
```

## Cloud Deployment

### AWS EC2

```bash
# Launch EC2 instance with GPU support (g4dn instances)
# Ubuntu 22.04 AMI

# SSH and setup
sudo apt update && sudo apt install -y docker.io
git clone <repo> && cd netra-sakhi-pro
docker build -t netra-sakhi .
docker run -d -p 8000:8000 \
  --gpus all \
  netra-sakhi
```

### Google Cloud Run

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/netra-sakhi
gcloud run deploy netra-sakhi \
  --image gcr.io/PROJECT_ID/netra-sakhi \
  --platform managed \
  --region us-central1 \
  --memory 4Gi
```

### Azure Container Instances

```bash
az container create \
  --resource-group myResourceGroup \
  --name netra-sakhi \
  --image netra-sakhi:latest \
  --ports 8000 \
  --environment-variables YOLO_MODEL=yolov8m
```

## Kubernetes Deployment

### Helm Values

```yaml
image: accessview:latest
replicas: 2
resources:
  requests:
    memory: "4Gi"
    cpu: "2"
  limits:
    memory: "8Gi"
    cpu: "4"
    nvidia.com/gpu: "1"
```

### Deploy

```bash
kubectl apply -f deployment.yaml
kubectl get pods
kubectl logs pod-name
```

## Environment Setup

### GPU Support (NVIDIA)

```bash
# Install NVIDIA Docker runtime
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | apt-key add -
apt-get install -y nvidia-docker2
systemctl restart docker
```

### Webcam Access

```bash
# Linux: Mount webcam device
docker run --device /dev/video0:/dev/video0

# macOS: Use docker-machine with USB support
# Windows: Use WSL2 with USB forwarding
```

## Performance Tuning

### Model Selection

- **Nano (3MB)**: Edge devices, real-time, lower accuracy
- **Small (27MB)**: Balanced performance
- **Medium (49MB)**: Better accuracy
- **Large (76MB)**: High accuracy
- **XLarge (168MB)**: Maximum accuracy

### Optimization Flags

```bash
# Use quantized models (faster)
# Reduce input resolution
# Enable batch processing
# Use GPU acceleration
```

## Monitoring & Logging

### Application Logs

```bash
# View logs
tail -f accessview.log

# Structured logging
cat accessview.log | jq '.timestamp, .level, .message'
```

### Health Checks

```bash
curl http://localhost:8000/health
# Returns: {"status": "healthy", "running": true, "model": "yolov8m"}
```

### Metrics

```bash
# CPU/Memory: Use system tools
# Detections: GET /stats
# FPS: Monitor frame timestamps
```

## Security

### 1. API Authentication

```python
# Enable in .env
API_KEY_ENABLED=true
```

### 2. HTTPS/SSL

```bash
# Use reverse proxy (nginx, caddy)
# Install certbot for Let's Encrypt
certbot certonly --standalone -d your-domain.com
```

### 3. Network Isolation

```bash
# Docker network
docker network create accessview-network
docker run --network accessview-network accessview
```

## Scaling

### Load Balancing

```bash
# Nginx configuration
upstream accessview {
    server 0.0.0.0:8001;
    server 0.0.0.0:8002;
    server 0.0.0.0:8003;
}
```

### Multiple Instances

```bash
# Start multiple instances on different ports
for i in {1..3}; do
    PORT=$((8000 + i)) python -m uvicorn app.main:app &
done
```

## Troubleshooting

### High Memory Usage

- Use smaller model (nano/small)
- Reduce batch size
- Enable model quantization

### High CPU/GPU Usage

- Reduce frame resolution
- Increase detection cooldown
- Disable unnecessary features

### WebSocket Connection Issues

- Check firewall rules
- Verify reverse proxy configuration
- Enable CORS if needed

## Backup & Recovery

### Database Backup

```bash
# SQLite backup
cp netra_sakhi.db netra_sakhi.db.backup
```

### Configuration Backup

```bash
# Backup environment
cp .env .env.backup
```

## Maintenance

### Regular Checks

- Monitor disk space (logs, database)
- Update dependencies quarterly
- Check model accuracy with new data
- Monitor API response times

### Cleanup

```bash
# Clean old logs
find . -name "*.log" -mtime +30 -delete

# Clean old database entries
# Run maintenance scripts
```

---

**For production deployments, consider:**

- Load balancing
- Database replication
- CDN for static assets
- Monitoring (Prometheus, Grafana)
- Log aggregation (ELK stack)
- Backup strategy
