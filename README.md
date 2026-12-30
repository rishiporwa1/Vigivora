# 🎯 Vigivora - Real-Time Distraction Detection System

**Vigivora** is a standalone **Windows desktop application** combining **Ultralytics YOLO tracking**, **MediaPipe 3D solvePnP Face Mesh with Camera Perspective Compensation**, and an interactive dashboard — no Python, browser, or terminal required.

---

## ⬇️ Download & Install (Windows)

[![Download VigivoraSetup.exe](https://img.shields.io/badge/Download-VigivoraSetup.exe-2563EB?style=for-the-badge&logo=windows)](https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe)

### Installation Steps
1. Click **Download `VigivoraSetup.exe`** above.
2. Run the downloaded **`VigivoraSetup.exe`** installer.
   *(If Windows SmartScreen appears for an unsigned build, click **More info → Run anyway**.)*
3. Follow the Setup Wizard (keep **Create a desktop shortcut** checked).
4. Click **Finish** — **Vigivora** will launch automatically.

### Running Later
- Double-click the **Vigivora** shortcut on your **Desktop** or in the **Start Menu**.
- Closing the Vigivora window cleanly shuts down the app and camera detector.

### Uninstalling
- Open **Windows Settings → Apps → Installed apps → Vigivora → Uninstall**.

> See [DESKTOP_SETUP_GUIDE.md](DESKTOP_SETUP_GUIDE.md) for how `VigivoraSetup.exe` is built and published via GitHub Releases.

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
├── desktop_launcher.py         # Native desktop app entry point (pywebview + Flask + detector)
├── Vigivora.spec               # PyInstaller build specification
├── installer/
│   └── vigivora_setup.iss      # Inno Setup 6 script → VigivoraSetup.exe
├── frontend/
│   └── index.html              # Desktop UI rendered inside native window
├── backend/
│   ├── app.py                  # Embedded local API & MJPEG streaming server
│   ├── config.py               # Configuration manager (%LOCALAPPDATA%\Vigivora when packaged)
│   ├── detector_web.py         # Real-time YOLO + MediaPipe detector engine
│   ├── lap.py                  # SciPy shim for Ultralytics ByteTrack
│   ├── tracker_config.yaml     # ByteTrack configuration
│   ├── requirements.txt        # Python dependencies
│   ├── yolov8n.pt              # YOLOv8n PyTorch weights
│   ├── yolov8n.onnx            # YOLOv8n ONNX model (DirectML GPU)
│   ├── face_landmarker.task    # MediaPipe Face Landmarker model
│   └── detector/               # Core computer vision modules
│       ├── __init__.py
│       ├── face_mesh.py
│       ├── yolo_tracker.py
│       └── detector_core.py
├── DESKTOP_SETUP_GUIDE.md      # Packaging & release guide
├── SYSTEM_ARCHITECTURE.md      # Architecture reference
└── README.md
```

---

## 🛠️ Run From Source (Developers Only)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
pip install pywebview pyinstaller
python desktop_launcher.py
```

---

## 📦 Build `VigivoraSetup.exe`

```powershell
.\.venv\Scripts\pyinstaller.exe --clean Vigivora.spec
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\vigivora_setup.iss
```

Output installer: `installer\output\VigivoraSetup.exe`

---

## ⚙️ Detection Thresholds & Live Customization

Fine-tune sensitivity live in the Vigivora app UI:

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