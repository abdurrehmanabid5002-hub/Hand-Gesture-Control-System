"""Slide navigation using swipe gestures and configurable key shortcuts."""

import time


class PresentationController:
    def __init__(self, keys=None):
        self.keys = keys or {
            "next": "right",
            "previous": "left",
            "zoom_in": ["ctrl", "add"],
            "zoom_out": ["ctrl", "subtract"],
        }
        self.enabled = False
        self.last_action = 0.0
        self.last_zoom_action = 0.0
        self.slide_cooldown = 0.8
        self.zoom_interval = 0.16
        self.message = "Presentation control is paused"

    def toggle(self):
        self.enabled = not self.enabled
        self.message = (
            "Presentation control active"
            if self.enabled
            else "Presentation control paused"
        )

    def update(self, gesture):
        if not self.enabled or gesture not in (
            "swipe_left",
            "swipe_right",
            "zoom_in",
            "zoom_out",
        ):
            return None
        now = time.monotonic()
        action = {
            "swipe_left": "next",
            "swipe_right": "previous",
            "zoom_in": "zoom_in",
            "zoom_out": "zoom_out",
        }[gesture]
        if action in ("zoom_in", "zoom_out"):
            if now - self.last_zoom_action < self.zoom_interval:
                return None
        elif now - self.last_action < self.slide_cooldown:
            return None
        try:
            import pyautogui

            key = self.keys.get(
                action,
                {
                    "next": "right",
                    "previous": "left",
                    "zoom_in": ["ctrl", "add"],
                    "zoom_out": ["ctrl", "subtract"],
                }[action],
            )
            if isinstance(key, list):
                pyautogui.hotkey(*key)
                display_key = "+".join(key)
            else:
                pyautogui.press(key)
                display_key = key
            if action in ("zoom_in", "zoom_out"):
                self.last_zoom_action = now
            else:
                self.last_action = now
            self.message = f"Sent {display_key} for {action.replace('_', ' ')}"
            return action
        except Exception as exc:
            self.message = f"Shortcut unavailable: {exc}"
            return None
