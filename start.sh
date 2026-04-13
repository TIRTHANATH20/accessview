#!/bin/bash

# AccessView Startup Script

set -e

echo "================================"
echo "  AccessView v2.0"
echo "  Advanced Visual Assistance"
echo "================================"
echo ""

# Check Python
echo "✓ Checking Python..."
if ! command -v python3.10 &> /dev/null && ! command -v python3 &> /dev/null; then
    echo "✗ Python 3.10+ not found"
    exit 1
fi

PYTHON=$(command -v python3.10 || command -v python3)
echo "  Using: $($PYTHON --version)"

# Check virtual environment
echo "✓ Setting up virtual environment..."
if [ ! -d "venv" ]; then
    $PYTHON -m venv venv
    echo "  Created new venv"
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install -q -r requirements.txt 2>/dev/null || pip install -r requirements.txt

# Check env file
if [ ! -f ".env" ]; then
    echo "✓ Creating .env from template..."
    cp .env.example .env
    echo "  Please review and edit .env if needed"
fi

# Download YOLOv8 model
echo "✓ Preparing models..."
python3 << 'EOF'
try:
    from ultralytics import YOLO
    import os
    
    model_size = os.getenv("YOLO_MODEL", "yolov8m")
    model_file = f"{model_size}.pt"
    
    if not os.path.exists(model_file):
        print(f"  Downloading {model_size}...")
        YOLO(f"{model_size}.pt")
        print(f"  ✓ Model ready")
    else:
        print(f"  ✓ Model found: {model_file}")
except Exception as e:
    print(f"  ✗ Error: {e}")
EOF

echo ""
echo "================================"
echo "  Starting Application"
echo "================================"
echo ""

# Run application
$PYTHON -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

