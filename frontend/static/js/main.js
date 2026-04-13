/* Main JavaScript Application */

const API_BASE = "http://localhost:8000";
const WS_BASE = "ws://localhost:8000";

let isRunning = false;
let wsStream = null;
let wsDetections = null;

// Initialization
document.addEventListener("DOMContentLoaded", async () => {
    console.log("Initializing Netra-Sakhi Pro...");
    await checkHealth();
    setupEventListeners();
});

// Health Check
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        updateStatus(true);
        console.log("Connected to backend:", data);
    } catch (error) {
        console.error("Backend unreachable:", error);
        updateStatus(false);
    }
}

// Update Status Indicator
function updateStatus(online) {
    const statusDot = document.getElementById("status-dot");
    const statusText = document.getElementById("status-text");
    
    if (online) {
        statusDot.classList.remove("offline");
        statusDot.classList.add("online");
        statusText.textContent = "Online";
    } else {
        statusDot.classList.remove("online");
        statusDot.classList.add("offline");
        statusText.textContent = "Offline";
    }
}

// Start Detection
async function startDetection() {
    try {
        const response = await fetch(`${API_BASE}/start`, { method: "POST" });
        const data = await response.json();
        
        if (response.ok) {
            isRunning = true;
            document.getElementById("start-btn").disabled = true;
            document.getElementById("stop-btn").disabled = false;
            document.getElementById("loading-indicator").style.display = "flex";
            
            // Start WebSocket connections
            connectWebSockets();
            
            console.log("Detection started");
        }
    } catch (error) {
        console.error("Failed to start detection:", error);
        alert("Failed to start detection");
    }
}

// Stop Detection
async function stopDetection() {
    try {
        const response = await fetch(`${API_BASE}/stop`, { method: "POST" });
        const data = await response.json();
        
        if (response.ok) {
            isRunning = false;
            document.getElementById("start-btn").disabled = false;
            document.getElementById("stop-btn").disabled = true;
            document.getElementById("loading-indicator").style.display = "none";
            
            // Close WebSocket connections
            if (wsStream) wsStream.close();
            if (wsDetections) wsDetections.close();
            
            console.log("Detection stopped");
        }
    } catch (error) {
        console.error("Failed to stop detection:", error);
    }
}

// Update Confidence Threshold
async function updateConfidence() {
    const confidence = parseFloat(document.getElementById("confidence-slider").value);
    document.getElementById("confidence-value").textContent = confidence.toFixed(2);
    
    try {
        await fetch(`${API_BASE}/settings?confidence=${confidence}`, { method: "PUT" });
    } catch (error) {
        console.error("Failed to update confidence:", error);
    }
}

// Update Language
async function updateLanguage() {
    const language = document.getElementById("language-select").value;
    
    try {
        await fetch(`${API_BASE}/settings?language=${language}`, { method: "PUT" });
    } catch (error) {
        console.error("Failed to update language:", error);
    }
}

// Update TTS Provider
async function updateTTSProvider() {
    const provider = document.getElementById("tts-select").value;
    
    try {
        await fetch(`${API_BASE}/settings?tts_provider=${provider}`, { method: "PUT" });
    } catch (error) {
        console.error("Failed to update TTS provider:", error);
    }
}

// Setup Event Listeners
function setupEventListeners() {
    // Confidence slider live update
    document.getElementById("confidence-slider").addEventListener("input", (e) => {
        document.getElementById("confidence-value").textContent = 
            parseFloat(e.target.value).toFixed(2);
    });
}

// Update Statistics
async function updateStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const data = await response.json();
        
        document.getElementById("stat-count").textContent = data.total_detections;
        document.getElementById("stat-tracked").textContent = data.tracked_objects;
        
        // Update class list
        const classList = document.getElementById("class-list");
        if (Object.keys(data.class_counts).length > 0) {
            classList.innerHTML = Object.entries(data.class_counts)
                .map(([cls, count]) => `
                    <div class="class-item">
                        <span>${cls}</span>
                        <span class="count">${count}</span>
                    </div>
                `)
                .join("");
        } else {
            classList.innerHTML = '<p class="placeholder">No detections yet</p>';
        }
    } catch (error) {
        console.error("Failed to update stats:", error);
    }
}

// Update stats every 2 seconds
setInterval(updateStats, 2000);

// Log
console.log("✓ Main application loaded");
