"""Launch user-configured websites from stable static gestures."""

import time
import webbrowser


class WebsiteLauncher:
    def __init__(self, mappings, confirmation=True):
        self.mappings = mappings
        self.confirmation = confirmation
        self.pending = None
        self.last_gesture = None
        self.last_open = 0.0
        self.cooldown = 4.0
        self.message = "Hold a mapped pose to select a website"

    def update(self, gesture):
        if gesture not in self.mappings:
            self.last_gesture = None
            return
        if gesture == self.last_gesture:
            return
        self.last_gesture = gesture
        site = self.mappings[gesture]
        if time.monotonic() - self.last_open < self.cooldown:
            return
        if self.pending != site:
            self.pending = site
            self.message = (
                f"Selected {site.get('name', 'website')}. Press Enter to open."
                if self.confirmation
                else ""
            )
            if not self.confirmation:
                self.confirm()

    def confirm(self):
        if not self.pending:
            return False
        try:
            opened = webbrowser.open(self.pending["url"], new=2)
            if opened:
                self.last_open = time.monotonic()
                self.message = f"Opened {self.pending.get('name', self.pending['url'])}"
                self.pending = None
                return True
            self.message = "No browser accepted the website request"
        except Exception as exc:
            self.message = f"Could not open website: {exc}"
        return False

    def cancel(self):
        self.pending = None
        self.message = "Website selection canceled"
