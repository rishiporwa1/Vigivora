# 🎯 Vigivora - Real-Time Distraction Detection System

**Vigivora** is an AI-powered attention monitoring system combining **Ultralytics YOLO tracking**, **MediaPipe 3D solvePnP Face Mesh with Camera Perspective Compensation**, and an interactive **Flask Web Dashboard**.

---

## 🌟 Key Features

- **Multi-Person Tracking & Phone Detection**: YOLO object tracking (`class 0` person, `class 67` phone) with ByteTrack spatial proximity matching.
- **MediaPipe 3D `solvePnP` Face Analysis**:
  - **3D Perspective Head Pose**: Uses OpenCV `solvePnP` with camera perspective offset compensation ($\text{pitch}_{\text{adjusted}} = \text{pitch}_{\text{raw}} - \text{offset}$) so people sitting upright in front are not misclassified as head down.
  - **Head-Crop Fallback Detection**: Automatically crops and upscales person head bounding boxes when full-frame detection misses small/distant faces in wide classroom frames (>90% coverage).
  - **Iris Gaze Tracking**: Measures horizontal and vertical eye gaze displacement.
- **Optimized for Short Video Clips**: Preset detection thresholds optimized for ~18-second video clips.
- **Dynamic Dashboard Sensitivity Control**: Modify detection parameters live from the Web UI sliders; settings automatically sync to the running detector.
- **Glassmorphic Web Dashboard**: Real-time stats, interactive sliders, person timelines, screenshot captures, and JSON report export.

---

## 🧱 Tech Stack

- **Frontend (`frontend/`)**: Static HTML5, CSS3, Vanilla JavaScript (no build step required).
- **Backend API (`backend/app.py`)**: Python 3.11+, Flask, Flask-CORS (REST API + MJPEG video stream).
- **AI / Computer Vision (`backend/detector_web.py` + `backend/detector/`)**:
  - **YOLOv8n** (`yolov8n.onnx` via ONNX Runtime DirectML, or `yolov8n.pt` via Ultralytics/PyTorch) + **ByteTrack** (`lap.py` SciPy shim) for person & phone tracking.
  - **MediaPipe Face Landmarker** (`face_landmarker.task`) + **OpenCV `solvePnP`** for 3D head pose & iris gaze tracking.
- **Storage (`backend/dashboard_data/`)**: Local JSON config/reports and JPEG violation captures.

---

## 📁 Directory Structure

```
Vigivora/
├── frontend/
│   ├── index.html              # Telemetry dashboard UI
│   └── config.js               # Runtime API_BASE configuration for split hosting
├── backend/
│   ├── app.py                  # Flask REST API & MJPEG streaming server
│   ├── config.py               # Centralized configuration & threshold manager
│   ├── detector_web.py         # Real-time YOLO + MediaPipe detector engine
│   ├── lap.py                  # SciPy shim for Ultralytics ByteTrack
│   ├── tracker_config.yaml     # ByteTrack configuration
│   ├── requirements.txt        # Python dependencies
│   ├── yolov8n.pt              # YOLOv8n PyTorch weights
│   ├── yolov8n.onnx            # YOLOv8n ONNX model (DirectML GPU)
│   ├── face_landmarker.task    # MediaPipe Face Landmarker model
│   ├── detector/               # Core computer vision modules
│   │   ├── __init__.py
│   │   ├── face_mesh.py
│   │   ├── yolo_tracker.py
│   │   └── detector_core.py
│   └── dashboard_data/         # Live config, reports, and screenshots
│       ├── config.json
│       ├── reports/
│       └── screenshots/
├── start.bat                   # Windows one-click launcher
├── stop.bat                    # Windows shutdown script
└── README.md
```

---

## 🚀 Quickstart Guide

### 1. Environment Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

### 2. Start Backend Server (Terminal 1)

```powershell
python backend\app.py
```
*(Starts Flask API & serves `frontend/index.html` on `http://localhost:5000`)*

### 3. Launch Detector Engine (Terminal 2)

```powershell
python -u backend\detector_web.py
```

---

## 🌐 Hosting Guide

- **Frontend (`frontend/`)**: Pure static files (`index.html` + `config.js`). Host on **Vercel, Netlify, Cloudflare Pages, GitHub Pages**, or Nginx. Set `window.VIGIVORA_API_BASE` in `frontend/config.js` to your backend URL (e.g. `https://api.yourdomain.com/api`).
- **Backend (`backend/`)**: Requires a persistent Python host (VPS/EC2/local machine) with camera/video access and CPU/GPU for YOLO + MediaPipe (not compatible with serverless functions). Expose port `5000` behind HTTPS (Nginx/Caddy/Cloudflare Tunnel) if hosting the frontend separately.

---

## ⚙️ Detection Thresholds & Live Customization

Fine-tune sensitivity live in the dashboard UI (`http://localhost:5000`):

| Parameter | Default | Description |
| :--- | :--- | :--- |
| **Phone Threshold** | `1.0s` | Seconds phone must be near person before triggering violation |
| **Gaze Away Threshold** | `1.0s` | Seconds gaze must look away before triggering violation |
| **Head Down Threshold** | `1.2s` | Seconds head must be tilted down/turned before triggering violation |
| **Gaze Angle Threshold** | `20.0°` | Iris offset sensitivity angle in degrees |
| **Head Pitch Threshold** | `22.0°` | Head tilt-down pitch threshold (perspective adjusted) |
| **Head Yaw Threshold** | `25.0°` | Head turn-side yaw threshold |
| **YOLO Confidence** | `0.25` | Object detection confidence threshold |
| **Grace Period** | `1.0s` | Flicker forgiveness period before resetting timers |

---

## 🔌 REST API Endpoints

- `GET /api/summary`: Active tracking count, statistics, and live view path.
- `GET /api/config`: Current detection configuration parameters.
- `POST /api/config`: Dynamically update live detection thresholds.
- `GET /api/violations`: All recorded violation events with screenshots.
- `POST /api/report/export`: Save a full JSON report to `dashboard_data/reports/`.
- `POST /api/reset`: Reset monitoring session data.