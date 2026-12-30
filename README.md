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

> See [docs/DESKTOP_SETUP_GUIDE.md](docs/DESKTOP_SETUP_GUIDE.md) for how `VigivoraSetup.exe` is built and published via GitHub Releases.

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

- **Desktop Shell (`main.py`)**: `pywebview` (native Windows WebView2 window).
- **UI (`app/ui/index.html`)**: HTML5, CSS3, Vanilla JavaScript (rendered locally inside the app window).
- **Local Engine (`app/server.py` + `app/engine.py`)**: Python 3.11+, Flask, Flask-CORS (in-process local API + MJPEG stream on `127.0.0.1:5000`).
- **AI / Computer Vision (`app/detector/` + `app/models/`)**:
  - **YOLOv8n** (`yolov8n.onnx` via ONNX Runtime DirectML, or `yolov8n.pt` via Ultralytics/PyTorch) + **ByteTrack** (`app/lap.py` SciPy shim) for person & phone tracking.
  - **MediaPipe Face Landmarker** (`face_landmarker.task`) + **OpenCV `solvePnP`** for 3D head pose & iris gaze tracking.
- **Storage**: `%LOCALAPPDATA%\Vigivora\dashboard_data` when installed (`app/dashboard_data` when run from source).

---

## 📁 Directory Structure

```
Vigivora/
├── app/                        # Desktop application source
│   ├── ui/
│   │   └── index.html          # Desktop UI rendered in native window
│   ├── detector/               # Core YOLO + MediaPipe modules
│   │   ├── __init__.py
│   │   ├── face_mesh.py
│   │   ├── yolo_tracker.py
│   │   └── detector_core.py
│   ├── models/                 # Bundled ML model weights
│   │   ├── face_landmarker.task
│   │   ├── yolov8n.onnx
│   │   └── yolov8n.pt
│   ├── server.py               # Embedded local API & MJPEG streaming server
│   ├── engine.py               # Real-time AI detector engine
│   ├── config.py               # Configuration manager
│   ├── lap.py                  # SciPy shim for Ultralytics ByteTrack
│   └── tracker_config.yaml     # ByteTrack configuration
├── docs/                       # Documentation
│   ├── DESKTOP_SETUP_GUIDE.md
│   └── SYSTEM_ARCHITECTURE.md
├── installer/                  # Build & installer configuration
│   ├── Vigivora.spec           # PyInstaller build specification
│   └── vigivora_setup.iss      # Inno Setup 6 script → VigivoraSetup.exe
├── main.py                     # Desktop app entry point
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

---

## 🛠️ Run From Source (Developers Only)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install pywebview pyinstaller
python main.py
```

---

## 📦 Build `VigivoraSetup.exe`

```powershell
.\.venv\Scripts\pyinstaller.exe --clean installer\Vigivora.spec
& "C:\Users\rishi\AppData\Local\Programs\Inno Setup 6\ISCC.exe" installer\vigivora_setup.iss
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