"""Rule-based static and dynamic gesture recognition for 21-point hands."""

from __future__ import annotations

from collections import deque
import math
import time

from .landmarks import finger_extensions, hand_center, pinch_distance, point
from .gesture_smoother import GestureSmoother


class GestureEngine:
    def __init__(self, stability_frames: int = 5, cooldown: float = 0.75):
        self.smoother = GestureSmoother(
            window=max(5, stability_frames + 2), stable_count=stability_frames
        )
        self.cooldown = cooldown
        self.last_action = {}
        self.history = {"Left": deque(maxlen=12), "Right": deque(maxlen=12)}
        self.two_hand_history = deque(maxlen=8)
        self._zoom_baseline = None

    @staticmethod
    def static_pose(landmarks, handedness="Right"):
        fingers = finger_extensions(landmarks, handedness)
        pinch = pinch_distance(landmarks)
        if pinch < 0.055:
            return "pinch", fingers
        extended = [name for name, value in fingers.items() if value]
        if len(extended) == 5:
            return "open_palm", fingers
        if not extended:
            return "fist", fingers
        if fingers["thumb"] and fingers["pinky"] and not any(fingers[n] for n in ("index", "middle", "ring")):
            return "shaka", fingers
        if fingers["thumb"] and not any(fingers[n] for n in ("index", "middle", "ring", "pinky")):
            return "thumb_up", fingers
        if all(fingers[n] for n in ("index", "middle", "ring", "pinky")):
            return "four", fingers
        if fingers["index"] and fingers["middle"] and fingers["ring"] and not fingers["pinky"] and not fingers["thumb"]:
            return "three", fingers
        if fingers["index"] and fingers["pinky"] and not fingers["middle"] and not fingers["ring"] and not fingers["thumb"]:
            return "rock", fingers
        if (
            fingers["index"]
            and fingers["middle"]
            and not fingers["ring"]
            and not fingers["pinky"]
        ):
            return "peace", fingers
        if fingers["index"] and not any(
            fingers[n] for n in ("middle", "ring", "pinky")
        ):
            return "index", fingers
        return "none", fingers

    def update(self, hands, now=None):
        """hands is [{landmarks, label, score}]; output a UI-friendly state."""
        now = time.monotonic() if now is None else now
        poses, positions, fingers, centers = {}, {}, {}, {}
        for hand in hands:
            label = hand.get("label", "Right")
            lms = hand["landmarks"]
            pose, ext = self.static_pose(lms, label)
            poses[label] = pose
            positions[label] = point(lms, 8)
            centers[label] = hand_center(lms)
            fingers[label] = ext
            self.history.setdefault(label, deque(maxlen=12)).append(
                (now, hand_center(lms))
            )
        dynamic = self._swipe(now)
        if len(positions) >= 2:
            pair = sorted(centers.items())[:2]
            sep = math.dist(pair[0][1], pair[1][1])
            self.two_hand_history.append((now, sep))
            if len(self.two_hand_history) >= 5:
                delta = sep - self.two_hand_history[-5][1]
                if delta > 0.045:
                    dynamic = "zoom_in"
                elif delta < -0.045:
                    dynamic = "zoom_out"
        else:
            self.two_hand_history.clear()
        # Keep pose selection stable between frames, while preserving dynamic gestures.
        raw = dynamic or (next(iter(poses.values())) if poses else "none")
        # Dynamic motions are short events; requiring several stable frames can
        # discard a valid swipe before it reaches the action router.
        stable = dynamic or self.smoother.update(raw)
        return {
            "gesture": stable,
            "raw_gesture": raw,
            "poses": poses,
            "positions": positions,
            "fingers": fingers,
            "hands_count": len(hands),
        }

    def _swipe(self, now):
        for label, history in self.history.items():
            if len(history) < 6:
                continue
            old_time, old = history[0]
            new_time, new = history[-1]
            dx = new[0] - old[0]
            if new_time - old_time <= 0.65 and abs(dx) >= 0.24:
                return "swipe_right" if dx > 0 else "swipe_left"
        return None

    def action_ready(self, action, now=None):
        now = time.monotonic() if now is None else now
        if now - self.last_action.get(action, -1e9) < self.cooldown:
            return False
        self.last_action[action] = now
        return True
