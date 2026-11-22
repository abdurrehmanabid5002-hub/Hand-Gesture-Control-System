"""Air drawing canvas with pinch-to-draw and finger-up pen control."""

from datetime import datetime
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
        self.output_dir = Path(
            output_dir or Path(__file__).resolve().parents[1] / "output" / "drawings"
        )

    def update(self, position, pinch_active, active=True):
        if not active or not pinch_active or position is None:
            self.last = None
            return
        x = int(position[0] * self.surface.get_width())
        y = int(position[1] * self.surface.get_height())
        point = (x, y)
        if self.last is None:
            pygame.draw.circle(
                self.surface,
                (10, 15, 23) if self.eraser else self.COLORS[self.color_index],
                point,
                self.brush_size // 2,
            )
        else:
            color = (10, 15, 23) if self.eraser else self.COLORS[self.color_index]
            pygame.draw.line(self.surface, color, self.last, point, self.brush_size)
            pygame.draw.circle(self.surface, color, point, self.brush_size // 2)
        self.last = point

    def clear(self):
        self.surface.fill((0, 0, 0, 0))
        self.last = None

    def save(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"drawing_{datetime.now():%Y%m%d_%H%M%S}.png"
        pygame.image.save(self.surface, path)
        return path
