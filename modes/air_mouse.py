"""Opt-in mouse automation. Fails safely and can be paused with Space."""


class AirMouse:
    def __init__(self, smoothing=0.32, right_click_gesture="peace"):
        self.enabled = False
        self.smoothing = smoothing
        self.right_click_gesture = right_click_gesture
        self.cursor = None
        self.pinch_was_down = False
        self.right_was_down = False
        self.dragging = False
        self.error = "Air Mouse is paused"
        try:
            import pyautogui

            pyautogui.FAILSAFE = True
            self.pyautogui = pyautogui
        except Exception as exc:
            self.pyautogui = None
            self.error = f"PyAutoGUI unavailable: {exc}"

    def toggle(self):
        if self.enabled:
            self.stop()
            self.error = "Air Mouse is paused"
            return
        self.enabled = self.pyautogui is not None
        self.error = (
            "Air Mouse active (move to a screen corner or press Esc to stop)"
            if self.enabled
            else "Air Mouse is paused"
        )

    def update(self, position, pinch, gesture):
        if not self.enabled or not self.pyautogui:
            return
        if position is not None:
            screen_w, screen_h = self.pyautogui.size()
            target = (
                max(1, min(screen_w - 2, int(position[0] * screen_w))),
                max(1, min(screen_h - 2, int(position[1] * screen_h))),
            )
            if self.cursor is None:
                self.cursor = target
            else:
                a = self.smoothing
                self.cursor = tuple(
                    int(a * n + (1 - a) * o) for n, o in zip(target, self.cursor)
                )
            self.pyautogui.moveTo(*self.cursor, duration=0)
        if pinch and not self.pinch_was_down:
            self.pyautogui.mouseDown()
            self.dragging = True
        elif not pinch and self.pinch_was_down:
            self.pyautogui.mouseUp()
            self.dragging = False
        self.pinch_was_down = pinch
        right = gesture == self.right_click_gesture
        if right and not self.right_was_down:
            self.pyautogui.click(button="right")
        self.right_was_down = right

    def stop(self):
        if self.pyautogui and self.dragging:
            try:
                self.pyautogui.mouseUp()
            except Exception:
                pass
        self.dragging = False
        self.enabled = False
