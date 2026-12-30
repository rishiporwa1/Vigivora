# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = [
    ("app/ui", "app/ui"),
    ("app/models", "app/models"),
    ("app/detector", "app/detector"),
    ("app/tracker_config.yaml", "app"),
    ("app/server.py", "app"),
    ("app/config.py", "app"),
    ("app/engine.py", "app"),
    ("app/lap.py", "app"),
]

for pkg in ("mediapipe", "ultralytics", "cv2"):
    try:
        datas += collect_data_files(pkg)
    except Exception:
        pass

hiddenimports = [
    "server",
    "config",
    "engine",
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
    ["main.py"],
    pathex=["app"],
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
