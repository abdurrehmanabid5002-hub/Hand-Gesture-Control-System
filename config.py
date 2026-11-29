"""Central configuration for AirControl Studio."""

from pathlib import Path

APP_NAME = "AirControl Studio"
ROOT = Path(__file__).resolve().parent
SETTINGS_PATH = ROOT / "data" / "settings" / "settings.json"
DRAWINGS_DIR = ROOT / "output" / "drawings"
GESTURE_SAMPLES_DIR = ROOT / "data" / "gestures"
WINDOW_SIZE = (1180, 760)
CAMERA_INDEX = 0
CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540
CAMERA_FPS = 30
MAX_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.6
MIN_TRACKING_CONFIDENCE = 0.55
GESTURE_STABILITY_FRAMES = 5
ACTION_COOLDOWN_SECONDS = 0.75
PRESENTATION_KEY_BINDINGS = {
    "next": "right",
    "previous": "left",
    "zoom_in": "+",
    "zoom_out": "-",
}
DEFAULT_SETTINGS = {
    "camera_index": CAMERA_INDEX,
    "mirror_camera": True,
    "mouse_smoothing": 0.32,
    "mouse_right_click_gesture": "peace",
    "website_confirmation": True,
    "website_gestures": {
        "fist": {"name": "YouTube", "url": "https://www.youtube.com"},
        "open_palm": {"name": "Google", "url": "https://www.google.com"},
        "peace": {"name": "GitHub", "url": "https://github.com"},
        "index": {"name": "Wikipedia", "url": "https://www.wikipedia.org"},
        "pinch": {"name": "Reddit", "url": "https://www.reddit.com"},
        "thumb_up": {"name": "LinkedIn", "url": "https://www.linkedin.com"},
        "three": {"name": "Amazon", "url": "https://www.amazon.com"},
        "four": {"name": "Stack Overflow", "url": "https://stackoverflow.com"},
        "rock": {"name": "Instagram", "url": "https://www.instagram.com"},
        "shaka": {"name": "ChatGPT", "url": "https://chatgpt.com"},
    },
    "presentation_keys": {
        "next": "right",
        "previous": "left",
        "zoom_in": ["ctrl", "add"],
        "zoom_out": ["ctrl", "subtract"],
    },
}
