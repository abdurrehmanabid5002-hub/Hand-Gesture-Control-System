"""Air drawing canvas with pinch-to-draw and finger-up pen control."""

from datetime import datetime
import math
from pathlib import Path
import pygame


class AirWriter:
    COLORS = [
        (80, 220, 170),
        (100, 160, 255),
        (255, 180, 80),
        (245, 100, 130),
        (245, 245, 245),
    ]

    def __init__(self, size=(760, 520), output_dir=None):
        self.surface = pygame.Surface(size, pygame.SRCALPHA)
        self.color_index, self.brush_size = 0, 8
        self.eraser = False
        self.last = None
        self.drawing = True
        self._open_palm_since = None
        self._open_palm_cleared = False
        self.output_dir = Path(
            output_dir or Path(__file__).resolve().parents[1] / "output" / "drawings"
        )

    def update(self, position, pinch_active, active=True):
        if not active or not pinch_active or position is None:
            self.last = None
            return
        x = position[0] * self.surface.get_width()
        y = position[1] * self.surface.get_height()
        point = (x, y)
        draw_color = (10, 15, 23) if self.eraser else self.COLORS[self.color_index]
        if self.last is None:
            pygame.draw.circle(
                self.surface,
                draw_color,
                (round(x), round(y)),
                self.brush_size // 2,
            )
        else:
            distance = math.dist(self.last, point)
            spacing = max(1.0, self.brush_size * 0.28)
            steps = max(1, min(48, math.ceil(distance / spacing)))
            start = self.last
            for step in range(1, steps + 1):
                fraction = step / steps
                end = (
                    self.last[0] + (point[0] - self.last[0]) * fraction,
                    self.last[1] + (point[1] - self.last[1]) * fraction,
                )
                start_px = (round(start[0]), round(start[1]))
                end_px = (round(end[0]), round(end[1]))
                pygame.draw.line(self.surface, draw_color, start_px, end_px, self.brush_size)
                pygame.draw.circle(self.surface, draw_color, end_px, self.brush_size // 2)
                start = end
        self.last = point

    def clear(self):
        self.surface.fill((0, 0, 0, 0))
        self.last = None

    def update_clear_gesture(self, palm_open, now, hold_seconds=0.65):
        """Clear once per open-palm hold; require a deliberate short hold."""
        if not palm_open:
            self._open_palm_since = None
            self._open_palm_cleared = False
            return False
        if self._open_palm_since is None:
            self._open_palm_since = now
            return False
        if not self._open_palm_cleared and now - self._open_palm_since >= hold_seconds:
            self.clear()
            self._open_palm_cleared = True
            return True
        return False

    def save(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"drawing_{datetime.now():%Y%m%d_%H%M%S}.png"
        pygame.image.save(self.surface, path)
        return path
