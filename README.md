<p align="center">
  <img src="app/ui/icon.png" alt="Vigivora Logo" width="140" />
</p>

# Vigivora - Real-Time Distraction Detection System

**Vigivora** is a standalone **Windows desktop application** combining **Ultralytics YOLO tracking**, **MediaPipe 3D solvePnP Face Mesh with Camera Perspective Compensation**, and an interactive dashboard — no Python, browser, or terminal required.

---

## ⬇️ Download & Install (Windows)

[![Download VigivoraSetup.exe](https://img.shields.io/badge/Download-VigivoraSetup.exe_(v1.0.0)-2563EB?style=for-the-badge&logo=windows)](https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe)
[![All Releases](https://img.shields.io/badge/GitHub-Releases_Page-181717?style=for-the-badge&logo=github)](https://github.com/rishiporwa1/Vigivora/releases/latest)

- **Direct Download (`VigivoraSetup.exe`):** https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe
- **Latest Release Notes & All Versions:** https://github.com/rishiporwa1/Vigivora/releases

### System Requirements
- **OS:** Windows 10 / Windows 11 (64-bit)
- **Download Size:** ~378 MB (`VigivoraSetup.exe`)
- **Disk Space:** ~1 GB free after installation
- **Hardware:** Webcam or video source (GPU optional; falls back to CPU automatically)
- **No prerequisites:** Python, Node.js, or browser setup is **not** required

### Step-by-Step Installation
1. **Download:** Click **Download `VigivoraSetup.exe`** above (or open the [Releases page](https://github.com/rishiporwa1/Vigivora/releases/latest) and download **`VigivoraSetup.exe`** under **Assets**).
2. **Run Setup:** Double-click the downloaded **`VigivoraSetup.exe`** file.
   - If Windows SmartScreen shows *"Windows protected your PC"* (unsigned installer), click **More info → Run anyway**.
3. **Install:** Follow the Setup Wizard prompts. Leave **Create a desktop shortcut** checked.
4. **Launch:** Click **Finish** — **Vigivora** opens automatically.

### Running & Using Later
- Double-click the **Vigivora** icon on your **Desktop** or open it from the **Start Menu**.
- Wait a few seconds on first launch while the AI models load and your camera initializes.
- Closing the **Vigivora** window cleanly stops the app and releases your camera.

### Updating
- Download and run the newest **`VigivoraSetup.exe`** from the [Releases page](https://github.com/rishiporwa1/Vigivora/releases/latest) — it updates your existing installation in place.

### Uninstalling
- Open **Windows Settings → Apps → Installed apps → Vigivora → Uninstall** (removes the program and shortcuts).
- User data (saved settings, screenshots, exported reports, and logs) is stored in `%LOCALAPPDATA%\Vigivora\`.

> **Developers / Maintainers:** See [docs/DESKTOP_SETUP_GUIDE.md](docs/DESKTOP_SETUP_GUIDE.md) for building and publishing new releases.

---

## 🌟 Key Features

- **Multi-Person Tracking & Phone Detection**: YOLO object tracking (`class 0` person, `class 67` phone) with ByteTrack spatial proximity matching.
- **MediaPipe 3D `solvePnP` Face Analysis**:
  - **3D Perspective Head Pose**: Uses OpenCV `solvePnP` with camera perspective offset compensation ($\text{pitch}_{\text{adjusted}} = \text{pitch}_{\text{raw}} - \text{offset}$) so people sitting upright in front are not misclassified as head down.
  - **Head-Crop Fallback Detection**: Automatically crops and upscales person head bounding boxes when full-frame detection misses small/distant faces in wide classroom frames (>90% coverage).
  - **Iris Gaze Tracking**: Measures horizontal and vertical eye gaze displacement.
- **Optimized for Short Video Clips**: Preset detection thresholds optimized for ~18-second video clips.
- **Dynamic Sensitivity Control**: Modify detection parameters live from the app UI sliders; settings automatically sync to the running detector.
- **Desktop Telemetry Dashboard**: Real-time stats, interactive sliders, person timelines, screenshot captures, and JSON report export inside a native Windows window.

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
│   │   ├── index.html          # Desktop UI rendered in native window
│   │   └── icon.png            # App logo / UI favicon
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
│   ├── vigivora_setup.iss      # Inno Setup 6 script → VigivoraSetup.exe
│   └── vigivora.ico            # Windows app & installer icon (transparent)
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
- `POST /api/report/export`: Save a full JSON report to `%LOCALAPPDATA%\Vigivora\dashboard_data\reports\`.
- `POST /api/reset`: Reset monitoring session data.