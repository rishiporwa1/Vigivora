"""
Vigivora Desktop Application Entry Point
Launches the Flask API, AI detector engine, and native Windows desktop window.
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


def wait_for_server(host: str, port: int, timeout: float = 25.0) -> bool:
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


def _setup_logging():
    """Redirect stdout/stderr to a log file when running as a windowless frozen exe."""
    if not getattr(sys, "frozen", False):
        return
    try:
        log_dir = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "Vigivora"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = open(log_dir / "vigivora.log", "a", encoding="utf-8", buffering=1)
        sys.stdout = log_file
        sys.stderr = log_file
        print(f"\n=== Vigivora started at {time.strftime('%Y-%m-%d %H:%M:%S')} ===")
    except Exception:
        pass


def main():
    _setup_logging()

    flask_thread = threading.Thread(target=start_flask, name="VigivoraAPI", daemon=True)
    flask_thread.start()

    if not wait_for_server(HOST, PORT):
        raise RuntimeError("Vigivora local backend failed to start on 127.0.0.1:5000.")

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
