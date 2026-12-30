# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = [
    ("frontend", "frontend"),
    ("backend/yolov8n.onnx", "backend"),
    ("backend/yolov8n.pt", "backend"),
    ("backend/face_landmarker.task", "backend"),
    ("backend/tracker_config.yaml", "backend"),
    ("backend/detector", "backend/detector"),
    ("backend/app.py", "backend"),
    ("backend/config.py", "backend"),
    ("backend/detector_web.py", "backend"),
    ("backend/lap.py", "backend"),
]

for pkg in ("mediapipe", "ultralytics", "cv2"):
    try:
        datas += collect_data_files(pkg)
    except Exception:
        pass

hiddenimports = [
    "app",
    "config",
    "detector_web",
    "lap",
    "detector",
    "detector.detector_core",
    "detector.face_mesh",
    "detector.yolo_tracker",
    "flask",
    "flask_cors",
    "requests",
    "PIL",
    "PIL.Image",
    "cv2",
    "numpy",
    "scipy",
    "scipy.optimize",
    "onnxruntime",
    "mediapipe",
    "ultralytics",
    "yaml",
    "webview",
] + collect_submodules("webview")

a = Analysis(
    ["desktop_launcher.py"],
    pathex=["backend"],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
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
    console=False,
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
