# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parent
APP = ROOT / "app"

datas = [
    (str(APP / "ui"), "app/ui"),
    (str(APP / "models"), "app/models"),
    (str(APP / "detector"), "app/detector"),
    (str(APP / "tracker_config.yaml"), "app"),
    (str(APP / "server.py"), "app"),
    (str(APP / "config.py"), "app"),
    (str(APP / "engine.py"), "app"),
    (str(APP / "lap.py"), "app"),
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
    [str(ROOT / "main.py")],
    pathex=[str(APP)],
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
    icon=str(ROOT / "installer" / "vigivora.ico"),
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
