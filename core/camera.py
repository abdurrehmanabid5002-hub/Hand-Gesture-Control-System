"""Background webcam capture and MediaPipe Hands inference."""

from __future__ import annotations

import threading
import time
import importlib
import sys
import types


def _load_mediapipe():
    """Load MediaPipe, tolerating a blocked optional plotting extension.

    MediaPipe 0.10.21 imports drawing helpers (and matplotlib.pyplot) at
    package startup, although this app draws landmarks with Pygame. On locked
    Windows installs, Matplotlib's ft2font DLL can be denied by application
    control. The no-op plotting module is safe because we never call those
    plotting helpers.
    """
    try:
        return importlib.import_module("mediapipe")
    except (ImportError, OSError) as exc:
        if "ft2font" not in str(exc).lower():
            raise
        for name in tuple(sys.modules):
            if (
                name == "mediapipe"
                or name.startswith("mediapipe.")
                or name == "matplotlib"
                or name.startswith("matplotlib.")
            ):
                sys.modules.pop(name, None)
        matplotlib = types.ModuleType("matplotlib")
        matplotlib.__path__ = []
        pyplot = types.ModuleType("matplotlib.pyplot")
        matplotlib.pyplot = pyplot
        sys.modules["matplotlib"] = matplotlib
        sys.modules["matplotlib.pyplot"] = pyplot
        return importlib.import_module("mediapipe")


class CameraWorker:
    def __init__(self, camera_index=0, width=960, height=540, mirror=True):
        self.camera_index, self.width, self.height, self.mirror = (
            camera_index,
            width,
            height,
            mirror,
        )
        self._lock = threading.Lock()
        self._latest = (None, [], "Starting camera…")
        self._stop = threading.Event()
        self._thread = None
        self._capture = None
        self._first_frame = None
        self._hands = None
        self._cv2 = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._set(None, [], "Opening webcam…")
        self._thread = threading.Thread(
            target=self._run, name="aircontrol-camera", daemon=True
        )
        self._thread.start()

    def switch_device(self, camera_index):
        """Reconnect to another Windows camera without restarting the app."""
        self.stop()
        self.camera_index = int(camera_index)
        if self._thread and self._thread.is_alive():
            self._set(None, [], "Waiting for the previous camera to close…")
            return False
        self.start()
        return True

    def _set(self, frame, hands, error=""):
        with self._lock:
            self._latest = (frame, hands, error)

    def snapshot(self):
        with self._lock:
            frame, hands, error = self._latest
            return frame, list(hands), error

    def _run(self):
        try:
            import cv2
            self._cv2 = cv2
        except ImportError as exc:
            self._set(
                None, [], f"Install project dependencies first: {exc.name or exc}"
            )
            return
        try:
            self._capture = self._open_capture(cv2)
            if self._capture is None:
                self._set(
                    None,
                    [],
                    f"No webcam opened. Check Windows Camera permissions, close other webcam apps, then try another camera index in Gesture Settings.",
                )
                return
            if self._stop.is_set():
                return
            self._set(None, [], "Webcam opened; loading hand tracker…")
            mp = _load_mediapipe()
            if self._stop.is_set():
                return
            self._hands = mp.solutions.hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                model_complexity=0,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.55,
            )
            while not self._stop.is_set():
                ok, frame = self._capture.read()
                if not ok:
                    self._set(None, [], "Webcam frame unavailable")
                    time.sleep(0.05)
                    continue
                if self.mirror:
                    frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = self._hands.process(rgb)
                detected = []
                if result.multi_hand_landmarks:
                    for i, lms in enumerate(result.multi_hand_landmarks):
                        label, score = "Right", 0.0
                        if result.multi_handedness and i < len(result.multi_handedness):
                            category = result.multi_handedness[i].classification[0]
                            label, score = category.label, float(category.score)
                        detected.append(
                            {
                                "landmarks": lms.landmark,
                                "label": label,
                                "score": score,
                                "landmark_object": lms,
                            }
                        )
                self._set(frame, detected, "")
        except Exception as exc:
            self._set(None, [], f"Camera error: {exc}")
        finally:
            if self._capture:
                self._capture.release()
            if self._hands:
                self._hands.close()

    def _open_capture(self, cv2):
        """Try the selected and nearby cameras across Windows capture APIs."""
        indices = list(dict.fromkeys((self.camera_index, 0, 1, 2)))
        backends = (
            (cv2.CAP_ANY, "automatic backend"),
            (cv2.CAP_DSHOW, "DirectShow"),
            (cv2.CAP_MSMF, "Media Foundation"),
        )
        for index in indices:
            for backend, backend_name in backends:
                if self._stop.is_set():
                    return None
                self._set(None, [], f"Trying camera {index} ({backend_name})…")
                capture = cv2.VideoCapture(index, backend)
                if capture.isOpened():
                    capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
                    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
                    capture.set(cv2.CAP_PROP_FPS, 30)
                    capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    ok, first_frame = capture.read()
                    if ok and first_frame is not None:
                        self._capture = capture
                        self._first_frame = first_frame
                        self._set(first_frame, [], f"Camera {index} ready; loading hand tracker…")
                        return capture
                capture.release()
        return None

    def stop(self):
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)
