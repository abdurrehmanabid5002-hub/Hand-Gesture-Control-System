"""Reusable dark dashboard components."""

import pygame

BG = (14, 19, 29)
PANEL = (25, 33, 48)
PANEL_HI = (34, 47, 66)
TEXT = (238, 243, 250)
MUTED = (150, 165, 184)
ACCENT = (71, 220, 174)
BLUE = (99, 157, 255)
RED = (244, 103, 125)


def rounded(surface, rect, color, radius=12, border=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border, rect, width=1, border_radius=radius)


class Dashboard:
    def __init__(self):
        pygame.font.init()
        self.title = pygame.font.SysFont("Segoe UI", 32, bold=True)
        self.body = pygame.font.SysFont("Segoe UI", 19)
        self.small = pygame.font.SysFont("Segoe UI", 15)
        self.buttons = []

    def text(self, surface, value, x, y, color=TEXT, font=None):
        surface.blit((font or self.body).render(str(value), True, color), (x, y))

    def header(self, surface, mode, gesture):
        self.text(surface, "AIRCONTROL", 30, 19, ACCENT, self.small)
        self.text(surface, mode, 30, 43, TEXT, self.title)
        self.text(
            surface,
            f"GESTURE  {gesture.replace('_', ' ').upper()}",
            750,
            31,
            MUTED,
            self.small,
        )

    def button(self, surface, label, rect, selected=False, color=None):
        rounded(
            surface,
            rect,
            color or (PANEL_HI if selected else PANEL),
            10,
            ACCENT if selected else None,
        )
        rendered = self.body.render(label, True, TEXT)
        surface.blit(rendered, rendered.get_rect(center=rect.center))

    def menu(self, surface, active_mode, camera_state):
        self.buttons = []
        self.header(surface, "Gesture control studio", "dashboard")
        self.text(surface, "Choose a mode", 42, 112, MUTED)
        names = [
            ("Air Writing", "writing"),
            ("Air Drawing", "drawing"),
            ("Air Games", "games"),
            ("Presentation Controller", "presentation"),
            ("Website Launcher", "websites"),
            ("Air Mouse", "mouse"),
            ("Gesture Settings", "settings"),
            ("Exit Application", "exit"),
        ]
        for i, (label, mode) in enumerate(names):
            col, row = i % 2, i // 2
            rect = pygame.Rect(42 + col * 294, 156 + row * 92, 272, 70)
            self.button(
                surface,
                label,
                rect,
                active_mode == mode,
                RED if mode == "exit" else None,
            )
            self.buttons.append((rect, mode))
        cam_rect = pygame.Rect(662, 116, 470, 416)
        rounded(surface, cam_rect, PANEL, 14)
        self.text(surface, "CAMERA PREVIEW", 682, 128, MUTED, self.small)
        if camera_state is None:
            self.text(surface, "Waiting for camera…", 795, 308, MUTED)
        else:
            self.text(
                surface,
                camera_state,
                681,
                541,
                (
                    RED
                    if "Could not" in camera_state or "error" in camera_state.lower()
                    else MUTED
                ),
                self.small,
            )
        self.text(surface, "Shortcuts", 42, 550, ACCENT, self.small)
        self.text(
            surface,
            "1–8 choose a mode   •   Esc returns here   •   Q exits",
            42,
            576,
            MUTED,
            self.small,
        )
        self.text(
            surface,
            "Mouse automation stays paused until you enable Air Mouse.",
            42,
            616,
            MUTED,
            self.small,
        )

    def hit_test(self, position):
        for rect, mode in self.buttons:
            if rect.collidepoint(position):
                return mode
        return None
