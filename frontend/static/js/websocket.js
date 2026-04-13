/* WebSocket Communication */

// Connect to WebSocket streams
function connectWebSockets() {
    connectFrameStream();
    connectDetectionStream();
}

// Frame Streaming WebSocket
function connectFrameStream() {
    wsStream = new WebSocket(`${WS_BASE}/ws/stream`);
    
    wsStream.onopen = () => {
        console.log("Frame WebSocket connected");
    };
    
    wsStream.onmessage = (event) => {
        try {
            const message = JSON.parse(event.data);
            
            if (message.type === "frame") {
                const frameDisplay = document.getElementById("frame-display");
                frameDisplay.src = `data:image/jpeg;base64,${message.data}`;
                
                // Hide loading indicator on first frame
                const loader = document.getElementById("loading-indicator");
                if (loader.style.display !== "none") {
                    loader.style.display = "none";
                }
            }
        } catch (error) {
            console.debug("Frame parsing error:", error);
        }
    };
    
    wsStream.onerror = (error) => {
        console.error("Frame WebSocket error:", error);
    };
    
    wsStream.onclose = () => {
        console.log("Frame WebSocket disconnected");
    };
}

// Detection Stream WebSocket
function connectDetectionStream() {
    wsDetections = new WebSocket(`${WS_BASE}/ws/detections`);
    
    wsDetections.onopen = () => {
        console.log("Detection WebSocket connected");
    };
    
    wsDetections.onmessage = (event) => {
        try {
            const message = JSON.parse(event.data);
            
            if (message.type === "detections") {
                updateDetectionFeed(message.objects);
            }
        } catch (error) {
            console.debug("Detection parsing error:", error);
        }
    };
    
    wsDetections.onerror = (error) => {
        console.error("Detection WebSocket error:", error);
    };
    
    wsDetections.onclose = () => {
        console.log("Detection WebSocket disconnected");
    };
}

// Update Detection Feed
function updateDetectionFeed(objects) {
    const detectionList = document.getElementById("detection-list");
    
    if (!objects || objects.length === 0) {
        detectionList.innerHTML = '<p class="placeholder">Waiting for detections...</p>';
        return;
    }
    
    detectionList.innerHTML = objects
        .map(obj => `
            <div class="detection-item">
                <span class="name">${obj.name}</span>
                <span class="confidence">${(obj.confidence * 100).toFixed(0)}%</span>
            </div>
        `)
        .join("");
}

console.log("✓ WebSocket module loaded");
