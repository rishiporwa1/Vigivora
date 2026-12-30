# Vigivora — Desktop Software & Installer (`VigivoraSetup.exe`) Guide

This guide converts **Vigivora** from a browser-based website into a standalone **Windows Desktop Application** distributed as a downloadable setup installer (`VigivoraSetup.exe`).

When a user visits the repository:
1. They see clear instructions and a **Download `VigivoraSetup.exe`** link directly in `README.md`.
2. Downloading runs the **Vigivora Setup Wizard** (`VigivoraSetup.exe`).
3. Installing places **Vigivora** in `Program Files` with a **Desktop shortcut** and **Start Menu shortcut**.
4. Clicking **Vigivora** launches the native desktop window directly (no Python install, no terminals, no browser).

---

## 1. Target Architecture

Instead of launching two terminals (`backend/app.py` + `backend/detector_web.py`) and opening `http://localhost:5000` in a browser:

```text
Vigivora.exe (single-click desktop app)
 ├── Starts Flask API locally on 127.0.0.1:5000 (background daemon thread)
 ├── Starts YOLO + MediaPipe Detector Engine (background daemon thread)
 ├── Opens native Windows WebView2 window (pywebview) loading the UI
 └── On window close → stops detector & exits cleanly
```

| Tool | Purpose |
| :--- | :--- |
| **pywebview** | Renders `frontend/index.html` inside a native Windows app window (uses built-in Edge WebView2) |
| **PyInstaller** | Bundles Python, dependencies, models (`yolov8n.onnx`, `yolov8n.pt`, `face_landmarker.task`), and frontend into `dist\Vigivora\Vigivora.exe` |
| **Inno Setup 6** | Packages `dist\Vigivora\` into a single clickable installer: `VigivoraSetup.exe` |
| **GitHub Releases** | Hosts `VigivoraSetup.exe` so the README download button works without bloating the Git repo |

---

## 2. Required Code Adjustments Before Packaging

### A. Writable Data Directory (`%LOCALAPPDATA%\Vigivora`)
Inside `C:\Program Files\Vigivora\`, Windows blocks normal users from writing files. Update `backend/config.py` and `backend/app.py` to store runtime data (`config.json`, `reports/`, `screenshots/`) in `%LOCALAPPDATA%\Vigivora\dashboard_data` when running as a frozen `.exe`:

```python
import os
import sys
from pathlib import Path

def get_resource_dir() -> Path:
    """Read-only bundled resources (frontend, models, yaml)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent

def get_data_dir() -> Path:
    """Writable user data directory."""
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "Vigivora"
    else:
        base = Path(__file__).resolve().parent
    data_dir = base / "dashboard_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir
```

Update:
- `backend/config.py`: `CONFIG_FILE_PATH = get_data_dir() / "config.json"`
- `backend/app.py`:
  - `FRONTEND_DIR = get_resource_dir() / "frontend"`
  - `DATA_DIR = get_data_dir()`
  - `SCREENSHOTS_DIR = DATA_DIR / "screenshots"`
  - `REPORTS_DIR = DATA_DIR / "reports"`

### B. Ensure `detector_web.py` Exposes a Callable `main()`
Make sure `backend/detector_web.py` can be imported and started on a background thread (not only via `python backend\detector_web.py`), and that it uses `127.0.0.1:5000` (matching `frontend/config.js` and `backend/config.py`).

### C. Avoid Hardcoded Python Paths
`start.bat` currently points to `C:\Users\rishi\AppData\Local\Python\bin\python.exe`. It is no longer needed by end users once packaged into `Vigivora.exe`.

---

## 3. Add the Desktop Launcher (`desktop_launcher.py`)

Create `desktop_launcher.py` in the project root:

```python
"""
Vigivora Desktop Application Entry Point
Launches the Flask API, AI detector thread, and native desktop window.
"""

import os
import socket
import sys
import threading
import time
from pathlib import Path

import webview

BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
BACKEND_DIR = BASE_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

HOST = "127.0.0.1"
PORT = 5000
URL = f"http://{HOST}:{PORT}"


def wait_for_server(host: str, port: int, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def start_flask():
    import app as flask_app
    flask_app.app.run(
        host=HOST,
        port=PORT,
        debug=False,
        use_reloader=False,
        threaded=True,
    )


def start_detector():
    time.sleep(1.5)
    try:
        import detector_web
        if hasattr(detector_web, "main"):
            detector_web.main()
    except Exception as exc:
        print(f"[Vigivora] Detector error: {exc}", flush=True)


def main():
    flask_thread = threading.Thread(target=start_flask, name="VigivoraAPI", daemon=True)
    flask_thread.start()

    if not wait_for_server(HOST, PORT):
        raise RuntimeError("Vigivora local backend failed to start.")

    detector_thread = threading.Thread(target=start_detector, name="VigivoraDetector", daemon=True)
    detector_thread.start()

    webview.create_window(
        title="Vigivora — Real-Time Distraction Detection",
        url=URL,
        width=1360,
        height=840,
        min_size=(1024, 680),
        confirm_close=True,
    )
    webview.start()


if __name__ == "__main__":
    main()
```

Install the desktop wrapper and packager:

```powershell
.\.venv\Scripts\Activate.ps1
pip install pywebview pyinstaller
```

---

## 4. Build `Vigivora.exe` with PyInstaller

Create `Vigivora.spec` in the project root:

```python
# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = [
    ("frontend", "frontend"),
    ("backend/yolov8n.onnx", "backend"),
    ("backend/yolov8n.pt", "backend"),
    ("backend/face_landmarker.task", "backend"),
    ("backend/tracker_config.yaml", "backend"),
    ("backend/detector", "backend/detector"),
]
datas += collect_data_files("mediapipe")
datas += collect_data_files("ultralytics")
datas += collect_data_files("cv2")

hiddenimports = [
    "flask",
    "flask_cors",
    "requests",
    "PIL",
    "cv2",
    "numpy",
    "scipy",
    "onnxruntime",
    "mediapipe",
    "ultralytics",
    "yaml",
    "webview",
    "detector",
    "detector.detector_core",
    "detector.face_mesh",
    "detector.yolo_tracker",
    "lap",
] + collect_submodules("webview")

a = Analysis(
    ["desktop_launcher.py"],
    pathex=["backend"],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Vigivora",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # No black terminal window when clicking Vigivora
    icon="assets/vigivora.ico",  # Optional: add your own .ico file or remove this line
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Vigivora",
)
```

> Use `--onedir` (`COLLECT`) instead of `--onefile` so the app launches in **1–3 seconds** instead of unpacking hundreds of MB of PyTorch/OpenCV/ONNX files on every click.

Build the executable:

```powershell
pyinstaller --clean Vigivora.spec
```

Verify it runs standalone before building the installer:

```powershell
.\dist\Vigivora\Vigivora.exe
```

---

## 5. Create the Setup Installer (`VigivoraSetup.exe`) with Inno Setup

1. Install **Inno Setup 6** on Windows: <https://jrsoftware.org/isinfo.php>
2. Create `installer/vigivora_setup.iss`:

```iss
#define MyAppName "Vigivora"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Vigivora"
#define MyAppURL "https://github.com/rishiporwa1/Vigivora"
#define MyAppExeName "Vigivora.exe"

[Setup]
AppId={{8F6E7C3A-4D2B-4B91-9E15-2C3D4E5F6A7B}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=output
OutputBaseFilename=VigivoraSetup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\Vigivora\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
```

3. Compile the installer (Inno Setup GUI **Build → Compile**, or CLI):

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\vigivora_setup.iss
```

Output:

```text
installer\output\VigivoraSetup.exe
```

---

## 6. Publish the Downloadable Installer via GitHub Releases

Do **not** commit `VigivoraSetup.exe` directly to Git (GitHub rejects files > 100 MB, and PyTorch + OpenCV + ONNX Runtime make the installer larger than that).

1. Go to `https://github.com/rishiporwa1/Vigivora/releases/new`
2. Set tag version to `v1.0.0` (title: `Vigivora v1.0.0`)
3. Drag and drop `installer\output\VigivoraSetup.exe` into **Attach binaries**
4. Click **Publish release**

Your permanent "always latest" download URL is now:

```text
https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe
```

---

## 7. Update `README.md` for End Users

Replace the hosting/quickstart top section of `README.md` with the following block so anyone visiting the repo immediately sees the download and setup instructions:

```markdown
## Download & Install (Windows)

Vigivora is distributed as a standalone Windows desktop application. No Python, Node, or terminal setup required.

[![Download VigivoraSetup.exe](https://img.shields.io/badge/Download-VigivoraSetup.exe-2563EB?style=for-the-badge&logo=windows)](https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe)

### Installation Steps
1. Click **Download `VigivoraSetup.exe`** above.
2. Run the downloaded `VigivoraSetup.exe` file.
   *(If Windows SmartScreen appears for an unsigned build, click **More info → Run anyway**.)*
3. Follow the Setup Wizard and leave **Create a desktop shortcut** checked.
4. Click **Finish** — **Vigivora** will launch automatically.

### Running Later
- Double-click the **Vigivora** icon on your **Desktop** or in the **Start Menu**.
- Closing the Vigivora window cleanly shuts down the app and camera detector.

### Uninstalling
- Open **Windows Settings → Apps → Installed apps → Vigivora → Uninstall**.
```

---

## 8. Release Checklist

- [ ] `backend/config.py` and `backend/app.py` write runtime data to `%LOCALAPPDATA%\Vigivora\dashboard_data` when frozen.
- [ ] `desktop_launcher.py` starts Flask (`127.0.0.1:5000`), detector thread, and `pywebview` window.
- [ ] `pyinstaller --clean Vigivora.spec` builds `dist\Vigivora\Vigivora.exe` with no missing-module errors.
- [ ] Running `dist\Vigivora\Vigivora.exe` on a clean Windows PC opens the UI, accesses webcam, tracks people, and saves reports.
- [ ] Inno Setup compiles `installer\output\VigivoraSetup.exe`.
- [ ] `VigivoraSetup.exe` is uploaded to GitHub Releases under `v1.0.0`.
- [ ] `README.md` links to `https://github.com/rishiporwa1/Vigivora/releases/latest/download/VigivoraSetup.exe`.
- [ ] Clean test: download from README link → install → launch from Desktop shortcut → verify camera + close cleanly.
