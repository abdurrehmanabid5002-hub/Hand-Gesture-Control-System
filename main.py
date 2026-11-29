"""AirControl Studio desktop application entry point."""

from __future__ import annotations

import sys
from pathlib import Path
import time

import pygame

from config import (
    APP_NAME,
    WINDOW_SIZE,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    GESTURE_STABILITY_FRAMES,
    ACTION_COOLDOWN_SECONDS,
)
from core.camera import CameraWorker
from core.gesture_engine import GestureEngine
from core.gesture_smoother import PointSmoother
from core.settings import Settings
from modes.air_writer import AirWriter
from modes.air_mouse import AirMouse
from modes.presentation import PresentationController
from modes.website_launcher import WebsiteLauncher
from modes.games.tic_tac_toe import TicTacToe
from modes.games.dot_merge import DotMerge
from modes.games.connect_dots import ConnectDots
from ui.dashboard import (
    Dashboard,
    BG,
    PANEL,
    PANEL_HI,
    TEXT,
    MUTED,
    ACCENT,
    BLUE,
    RED,
    rounded,
)

MODES = [
    "writing",
    "drawing",
    "games",
    "presentation",
    "websites",
    "mouse",
    "settings",
    "exit",
]
MODE_TITLES = {
    "writing": "Air Writing",
    "drawing": "Air Drawing",
    "games": "Air Games",
    "presentation": "Presentation Controller",
    "websites": "Website Launcher",
    "mouse": "Air Mouse",
    "settings": "Gesture Settings",
}


class AirControlApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(APP_NAME)
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.ui = Dashboard()
        self.settings = Settings()
        self.camera = CameraWorker(
            camera_index=int(self.settings.data["camera_index"]),
            width=CAMERA_WIDTH,
            height=CAMERA_HEIGHT,
            mirror=bool(self.settings.data.get("mirror_camera", True)),
        )
        self.camera.start()
        self.engine = GestureEngine(GESTURE_STABILITY_FRAMES, ACTION_COOLDOWN_SECONDS)
        self.writer = AirWriter()
        self.mouse = AirMouse(
            float(self.settings.data.get("mouse_smoothing", 0.32)),
            self.settings.data.get("mouse_right_click_gesture", "peace"),
        )
        self.presentation = PresentationController(
            self.settings.data.get("presentation_keys")
        )
        self.websites = WebsiteLauncher(
            self.settings.data.get("website_gestures", {}),
            bool(self.settings.data.get("website_confirmation", True)),
        )
        self.games = {
            "tic": TicTacToe(True),
            "merge": DotMerge(),
            "connect": ConnectDots(),
        }
        self.game_name = "tic"
        self.mode = "dashboard"
        self.play_area = pygame.Rect(44, 137, 760, 510)
        self.running = True
        self.paused = False
        self.last_pinch = False
        self.point_smoother = PointSmoother(0.4, adaptive=True)
        self.current_hand_position = None
        self.notice = ""
        self.notice_until = 0
        self.latest_state = {
            "gesture": "none",
            "positions": {},
            "poses": {},
            "hands_count": 0,
        }
        self.frame = None
        self.hands = []
        self.camera_error = ""

    def run(self):
        try:
            while self.running:
                self._events()
                self.frame, self.hands, self.camera_error = self.camera.snapshot()
                self.latest_state = self.engine.update(self.hands)
                self._update_modes()
                self._render()
                self.clock.tick(60)
        finally:
            self.mouse.stop()
            self.camera.stop()
            pygame.quit()

    def _events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q and (event.mod & pygame.KMOD_CTRL):
                    self.running = False
                elif event.key == pygame.K_ESCAPE:
                    self.mouse.stop()
                    self.mode = "dashboard"
                    self.paused = False
                elif self.mode == "dashboard":
                    if event.key in [
                        pygame.K_1,
                        pygame.K_2,
                        pygame.K_3,
                        pygame.K_4,
                        pygame.K_5,
                        pygame.K_6,
                        pygame.K_7,
                        pygame.K_8,
                    ]:
                        self._select_mode(MODES[event.key - pygame.K_1])
                    elif event.key == pygame.K_q:
                        self.running = False
                elif self.mode in ("writing", "drawing"):
                    if event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                    elif event.key == pygame.K_c:
                        self.writer.clear()
                        self._notice("Canvas cleared")
                    elif event.key == pygame.K_s:
                        path = self.writer.save()
                        self._notice(f"Saved {path.name}")
                    elif event.key == pygame.K_e:
                        self.writer.eraser = not self.writer.eraser
                    elif event.key == pygame.K_1:
                        self.writer.color_index = 0
                        self.writer.eraser = False
                    elif event.key == pygame.K_2:
                        self.writer.color_index = 1
                        self.writer.eraser = False
                    elif event.key == pygame.K_3:
                        self.writer.color_index = 2
                        self.writer.eraser = False
                    elif event.key == pygame.K_4:
                        self.writer.color_index = 3
                        self.writer.eraser = False
                    elif event.key == pygame.K_5:
                        self.writer.color_index = 4
                        self.writer.eraser = False
                    elif event.key in (pygame.K_EQUALS, pygame.K_PLUS):
                        self.writer.brush_size = min(40, self.writer.brush_size + 2)
                    elif event.key == pygame.K_MINUS:
                        self.writer.brush_size = max(2, self.writer.brush_size - 2)
                elif self.mode == "websites":
                    if event.key == pygame.K_RETURN:
                        self.websites.confirm()
                    elif event.key == pygame.K_BACKSPACE:
                        self.websites.cancel()
                elif self.mode == "presentation" and event.key == pygame.K_SPACE:
                    self.presentation.toggle()
                elif self.mode == "mouse" and event.key == pygame.K_SPACE:
                    self.mouse.toggle()
                elif self.mode == "games":
                    if event.key == pygame.K_1:
                        self.game_name = "tic"
                    elif event.key == pygame.K_2:
                        self.game_name = "merge"
                    elif event.key == pygame.K_3:
                        self.game_name = "connect"
                    elif event.key == pygame.K_r:
                        self._reset_game()
                    elif event.key == pygame.K_t and self.game_name == "tic":
                        self.games["tic"].vs_ai = not self.games["tic"].vs_ai
                        self.games["tic"].reset()
                        mode_name = "AI" if self.games["tic"].vs_ai else "two-player"
                        self._notice(f"Tic-Tac-Toe restarted in {mode_name} mode")
                elif self.mode == "settings":
                    if event.key == pygame.K_LEFT:
                        self.settings.data["camera_index"] = max(
                            0, int(self.settings.data["camera_index"]) - 1
                        )
                        self.settings.save()
                        self._reconnect_camera()
                    elif event.key == pygame.K_RIGHT:
                        self.settings.data["camera_index"] = (
                            int(self.settings.data["camera_index"]) + 1
                        )
                        self.settings.save()
                        self._reconnect_camera()
                    elif event.key == pygame.K_m:
                        self.settings.data["mirror_camera"] = not self.settings.data[
                            "mirror_camera"
                        ]
                        self.settings.save()
                        self.camera.mirror = bool(self.settings.data["mirror_camera"])
                        self._reconnect_camera()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.mode == "dashboard":
                    selected = self.ui.hit_test(event.pos)
                    if selected:
                        self._select_mode(selected)
                elif self.mode == "games":
                    self._game_click(event.pos)
                elif self.mode in ("writing", "drawing"):
                    if (
                        event.button == 1
                        and hasattr(self, "canvas_rect")
                        and self.canvas_rect.collidepoint(event.pos)
                    ):
                        local = (
                            (event.pos[0] - self.canvas_rect.x) / self.canvas_rect.w,
                            (event.pos[1] - self.canvas_rect.y) / self.canvas_rect.h,
                        )
                        self.writer.update(local, True)
                elif self.mode == "settings" and event.button == 1:
                    self._settings_click(event.pos)

    def _select_mode(self, mode):
        if mode == "exit":
            self.running = False
            return
        self.mode = mode
        self.paused = False
        self.last_pinch = False
        self.writer.update_clear_gesture(False, time.monotonic())
        self.point_smoother.reset()
        if mode == "mouse":
            self.mouse.stop()
            self._notice(
                "Air Mouse starts paused. Press Space to enable; Esc stops it."
            )

    def _notice(self, text, seconds=3):
        self.notice = str(text)
        self.notice_until = pygame.time.get_ticks() + int(seconds * 1000)

    def _active_hand(self):
        if not self.hands:
            return None
        return self.hands[0]

    def _update_modes(self):
        state = self.latest_state
        hand = self._active_hand()
        position = (
            self.point_smoother.update(state["positions"].get(hand["label"]))
            if hand
            else None
        )
        if hand is None:
            self.point_smoother.reset()
        self.current_hand_position = position
        pinching = bool(hand and state.get("poses", {}).get(hand["label"]) == "pinch")
        rising_pinch = pinching and not self.last_pinch
        self.last_pinch = pinching
        if self.mode in ("writing", "drawing"):
            palm_open = bool(
                not self.paused
                and hand
                and state.get("poses", {}).get(hand["label"]) == "open_palm"
            )
            if self.writer.update_clear_gesture(palm_open, time.monotonic()):
                self._notice("Canvas cleared with open palm")
            self.writer.update(position, pinching and not palm_open, not self.paused)
        elif self.mode == "presentation":
            self.presentation.update(state["gesture"])
        elif self.mode == "websites":
            self.websites.update(state["gesture"])
        elif self.mode == "mouse":
            self.mouse.update(position, pinching, state["gesture"])
        elif self.mode == "games" and rising_pinch and position:
            if self.game_name == "tic":
                cell = self._tic_cell(position)
                game = self.games["tic"]
                if cell is not None and game.play(cell):
                    game.ai_move()
            elif self.game_name == "merge":
                rc = self._merge_cell(position)
                if rc:
                    self.games["merge"].select(*rc)
            elif self.game_name == "connect":
                screen_position = (
                    position[0] * WINDOW_SIZE[0],
                    position[1] * WINDOW_SIZE[1],
                )
                area_position = (
                    (screen_position[0] - self.play_area.x) / self.play_area.w,
                    (screen_position[1] - self.play_area.y) / self.play_area.h,
                )
                self.games["connect"].select(area_position)

    def _tic_cell(self, p):
        rect = getattr(self, "tic_board", pygame.Rect(212, 184, 424, 424))
        x0, y0 = rect.x / WINDOW_SIZE[0], rect.y / WINDOW_SIZE[1]
        w, h = rect.w / WINDOW_SIZE[0], rect.h / WINDOW_SIZE[1]
        if x0 <= p[0] <= x0 + w and y0 <= p[1] <= y0 + h:
            col = min(2, int((p[0] - x0) / (w / 3)))
            row = min(2, int((p[1] - y0) / (h / 3)))
            return row * 3 + col

    def _merge_cell(self, p):
        rect = getattr(self, "merge_board", pygame.Rect(135, 184, 480, 420))
        x0, y0 = rect.x / WINDOW_SIZE[0], rect.y / WINDOW_SIZE[1]
        w, h = rect.w / WINDOW_SIZE[0], rect.h / WINDOW_SIZE[1]
        if x0 <= p[0] <= x0 + w and y0 <= p[1] <= y0 + h:
            col = min(6, int((p[0] - x0) / (w / 7)))
            row = min(5, int((p[1] - y0) / (h / 6)))
            return row, col

    def _game_click(self, pos):
        for i, name in enumerate(("tic", "merge", "connect")):
            if pygame.Rect(44 + i * 254, 658, 244, 40).collidepoint(pos):
                self.game_name = name
                return
        if self.game_name == "tic":
            game = self.games["tic"]
            if game.winner:
                if self.result_play_again_rect.collidepoint(pos):
                    game.reset()
                elif self.result_ai_rect.collidepoint(pos):
                    game.vs_ai = True
                    game.reset()
                elif self.result_two_player_rect.collidepoint(pos):
                    game.vs_ai = False
                    game.reset()
                return
            if self.tic_ai_button.collidepoint(pos):
                if not game.vs_ai:
                    game.vs_ai = True
                    game.reset()
                return
            if self.tic_two_player_button.collidepoint(pos):
                if game.vs_ai:
                    game.vs_ai = False
                    game.reset()
                return
        if self.game_name == "tic" and self.tic_board.collidepoint(pos):
            relx = (pos[0] - self.tic_board.x) / self.tic_board.w
            rely = (pos[1] - self.tic_board.y) / self.tic_board.h
            game = self.games["tic"]
            if game.play(min(2, int(rely * 3)) * 3 + min(2, int(relx * 3))):
                game.ai_move()
        elif self.game_name == "merge" and self.merge_board.collidepoint(pos):
            col = min(6, int((pos[0] - self.merge_board.x) / self.merge_board.w * 7))
            row = min(5, int((pos[1] - self.merge_board.y) / self.merge_board.h * 6))
            self.games["merge"].select(row, col)
        elif self.game_name == "connect":
            rel = (
                (pos[0] - self.play_area.x) / self.play_area.w,
                (pos[1] - self.play_area.y) / self.play_area.h,
            )
            self.games["connect"].select(rel)

    def _reset_game(self):
        self.games[self.game_name].reset()

    def _settings_click(self, pos):
        if getattr(self, "camera_setting_rect", pygame.Rect(0, 0, 0, 0)).collidepoint(
            pos
        ):
            self.settings.data["camera_index"] += 1
            self._reconnect_camera()
        elif getattr(self, "mirror_setting_rect", pygame.Rect(0, 0, 0, 0)).collidepoint(
            pos
        ):
            self.settings.data["mirror_camera"] = not self.settings.data[
                "mirror_camera"
            ]
            self.camera.mirror = bool(self.settings.data["mirror_camera"])
            self._reconnect_camera()
        elif getattr(
            self, "confirm_setting_rect", pygame.Rect(0, 0, 0, 0)
        ).collidepoint(pos):
            self.settings.data["website_confirmation"] = not self.settings.data[
                "website_confirmation"
            ]
            self.websites.confirmation = self.settings.data["website_confirmation"]
        self.settings.save()

    def _reconnect_camera(self):
        index = int(self.settings.data["camera_index"])
        if self.camera.switch_device(index):
            self._notice(f"Reconnecting to camera {index}…")
        else:
            self._notice("Camera is still closing; wait a moment and try again")

    def _render(self):
        self.screen.fill(BG)
        if self.mode == "dashboard":
            self._render_dashboard()
        else:
            self._render_mode()
        pygame.display.flip()

    def _camera_preview(self, rect):
        rounded(self.screen, rect, PANEL, 12)
        if self.frame is None:
            message = self.camera_error or "Waiting for webcam…"
            self.ui.text(
                self.screen,
                message[:60],
                rect.x + 15,
                rect.y + rect.h // 2 - 8,
                RED if self.camera_error else MUTED,
                self.ui.small,
            )
            return
        cv2 = self.camera._cv2
        preview = cv2.resize(self.frame, (rect.w, rect.h))
        rgb = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
        cam_surface = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))
        for hand in self.hands:
            points = [
                (int(lm.x * rect.w), int(lm.y * rect.h)) for lm in hand["landmarks"]
            ]
            for a, b in (
                (0, 1),
                (1, 2),
                (2, 3),
                (3, 4),
                (0, 5),
                (5, 6),
                (6, 7),
                (7, 8),
                (5, 9),
                (9, 10),
                (10, 11),
                (11, 12),
                (9, 13),
                (13, 14),
                (14, 15),
                (15, 16),
                (13, 17),
                (17, 18),
                (18, 19),
                (19, 20),
                (0, 17),
            ):
                pygame.draw.line(cam_surface, (69, 200, 164), points[a], points[b], 2)
            for x, y in points:
                pygame.draw.circle(cam_surface, (240, 248, 255), (x, y), 3)
        self.screen.blit(cam_surface, rect)

    def _render_dashboard(self):
        self.ui.menu(self.screen, self.mode, self.camera_error)
        self._camera_preview(pygame.Rect(662, 156, 470, 264))

    def _render_mode(self):
        title = MODE_TITLES.get(self.mode, self.mode)
        self.ui.header(self.screen, title, self.latest_state.get("gesture", "none"))
        self.ui.text(
            self.screen,
            "Esc dashboard  •  Pinch to select/draw  •  Webcam actions only run in the active mode",
            43,
            99,
            MUTED,
            self.ui.small,
        )
        self.play_area = pygame.Rect(44, 137, 760, 510)
        self._camera_preview(pygame.Rect(832, 145, 316, 178))
        rounded(self.screen, pygame.Rect(832, 337, 316, 310), PANEL, 14)
        if self.mode in ("writing", "drawing"):
            self._render_writer()
        elif self.mode == "games":
            self._render_games()
        elif self.mode == "presentation":
            self._render_presentation()
        elif self.mode == "websites":
            self._render_websites()
        elif self.mode == "mouse":
            self._render_mouse()
        elif self.mode == "settings":
            self._render_settings()
        if pygame.time.get_ticks() < self.notice_until:
            rounded(self.screen, pygame.Rect(832, 596, 316, 42), PANEL_HI, 9)
            self.ui.text(self.screen, self.notice[:38], 846, 607, ACCENT, self.ui.small)

    def _render_writer(self):
        self.canvas_rect = self.play_area
        rounded(self.screen, self.canvas_rect, (10, 15, 23), 14)
        overlay = pygame.Surface(self.canvas_rect.size, pygame.SRCALPHA)
        overlay.blit(self.writer.surface, (0, 0))
        self.screen.blit(overlay, self.canvas_rect)
        hand = self._active_hand()
        if hand:
            p = self.latest_state["positions"].get(hand["label"])
            if p:
                cursor = (
                    self.canvas_rect.x + int(p[0] * self.canvas_rect.w),
                    self.canvas_rect.y + int(p[1] * self.canvas_rect.h),
                )
                pygame.draw.circle(
                    self.screen,
                    (
                        ACCENT
                        if self.latest_state["poses"].get(hand["label"]) == "pinch"
                        else BLUE
                    ),
                    cursor,
                    9,
                    2,
                )
        rounded(self.screen, pygame.Rect(44, 658, 760, 40), PANEL, 9)
        self.ui.text(
            self.screen,
            "Pinch + move to draw  •  Space pause  •  1–4 color  •  E eraser  •  +/- brush  •  C clear  •  S save",
            58,
            668,
            MUTED,
            self.ui.small,
        )
        if self.writer.eraser:
            self.ui.text(self.screen, "ERASER", 713, 668, ACCENT, self.ui.small)
        self.ui.text(self.screen, f"Brush {self.writer.brush_size}px", 850, 358, TEXT)
        self.ui.text(self.screen, "Hold open palm to clear", 850, 442, MUTED, self.ui.small)
        for i, color in enumerate(self.writer.COLORS):
            pygame.draw.circle(self.screen, color, (868 + i * 48, 406), 15)
            if i == self.writer.color_index:
                pygame.draw.circle(self.screen, TEXT, (868 + i * 48, 406), 19, 2)

    def _render_games(self):
        rounded(self.screen, self.play_area, (10, 15, 23), 14)
        tabs = [
            ("1  Tic-Tac-Toe", "tic"),
            ("2  Dot Merge", "merge"),
            ("3  Connect Dots", "connect"),
        ]
        for i, (label, name) in enumerate(tabs):
            self.ui.button(
                self.screen,
                label,
                pygame.Rect(44 + i * 254, 658, 244, 40),
                self.game_name == name,
            )
        if self.game_name == "tic":
            self._draw_tic()
        elif self.game_name == "merge":
            self._draw_merge()
        else:
            self._draw_connect()
        self._draw_game_cursor()
        self.ui.text(
            self.screen,
            "Move index finger to aim  •  Pinch to select  •  R restart",
            844,
            360,
            MUTED,
            self.ui.small,
        )
        if self.game_name == "tic" and self.games["tic"].winner:
            self._draw_tic_result()

    def _game_pointer(self):
        hand = self._active_hand()
        if hand is None:
            return None, False
        label = hand["label"]
        position = self.current_hand_position
        if position is None:
            return None, False
        pose = self.latest_state.get("poses", {}).get(label, "none")
        extended = self.latest_state.get("fingers", {}).get(label, {}).get("index", False)
        # Keep the pointer visible while pinching so users see selection feedback.
        return position, bool(extended or pose == "pinch")

    def _draw_game_cursor(self):
        position, visible = self._game_pointer()
        if not visible or position is None:
            return
        cursor = (int(position[0] * WINDOW_SIZE[0]), int(position[1] * WINDOW_SIZE[1]))
        hand = self._active_hand()
        pinching = bool(hand and self.latest_state.get("poses", {}).get(hand["label"]) == "pinch")
        color = ACCENT if pinching else (255, 210, 105)
        if self.game_name == "tic" and self.tic_board.collidepoint(cursor):
            cell = self._tic_cell(position)
            if cell is not None:
                row, col = divmod(cell, 3)
                cell_rect = pygame.Rect(
                    self.tic_board.x + col * self.tic_board.w // 3 + 5,
                    self.tic_board.y + row * self.tic_board.h // 3 + 5,
                    self.tic_board.w // 3 - 10,
                    self.tic_board.h // 3 - 10,
                )
                pygame.draw.rect(self.screen, color, cell_rect, 3, border_radius=7)
                game = self.games["tic"]
                if not game.winner and not game.board[cell]:
                    center = cell_rect.center
                    ghost = (78, 128, 112) if game.turn == "X" else (78, 112, 160)
                    if game.turn == "X":
                        pygame.draw.line(self.screen, ghost, (center[0]-22, center[1]-22), (center[0]+22, center[1]+22), 4)
                        pygame.draw.line(self.screen, ghost, (center[0]+22, center[1]-22), (center[0]-22, center[1]+22), 4)
                    else:
                        pygame.draw.circle(self.screen, ghost, center, 24, 4)
        elif self.game_name == "merge" and self.merge_board.collidepoint(cursor):
            rc = self._merge_cell(position)
            if rc:
                row, col = rc
                center = (self.merge_board.x + col * 68 + 34, self.merge_board.y + row * 68 + 34)
                pygame.draw.circle(self.screen, color, center, 31, 3)
                for r, c in self.games["merge"].group(row, col):
                    pygame.draw.circle(
                        self.screen,
                        (255, 255, 255),
                        (self.merge_board.x + c * 68 + 34, self.merge_board.y + r * 68 + 34),
                        29,
                        2,
                    )
        elif self.game_name == "connect" and self.play_area.collidepoint(cursor):
            pygame.draw.circle(self.screen, color, cursor, 15, 3)
        else:
            return
        pygame.draw.circle(self.screen, color, cursor, 6)

    def _draw_tic(self):
        self.tic_board = pygame.Rect(212, 184, 424, 424)
        game = self.games["tic"]
        for i in range(1, 3):
            pygame.draw.line(
                self.screen,
                PANEL_HI,
                (self.tic_board.x + i * 141, self.tic_board.y),
                (self.tic_board.x + i * 141, self.tic_board.bottom),
                5,
            )
            pygame.draw.line(
                self.screen,
                PANEL_HI,
                (self.tic_board.x, self.tic_board.y + i * 141),
                (self.tic_board.right, self.tic_board.y + i * 141),
                5,
            )
        for idx, value in enumerate(game.board):
            if value:
                r, c = divmod(idx, 3)
                center = (
                    self.tic_board.x + c * 141 + 70,
                    self.tic_board.y + r * 141 + 70,
                )
                if value == "X":
                    pygame.draw.line(
                        self.screen,
                        ACCENT,
                        (center[0] - 32, center[1] - 32),
                        (center[0] + 32, center[1] + 32),
                        9,
                    )
                    pygame.draw.line(
                        self.screen,
                        ACCENT,
                        (center[0] + 32, center[1] - 32),
                        (center[0] - 32, center[1] + 32),
                        9,
                    )
                else:
                    pygame.draw.circle(self.screen, BLUE, center, 42, 9)
        status = f"Scores  X {game.scores['X']}   O {game.scores['O']}   Draws {game.scores['draw']}  •  {'AI' if game.vs_ai else 'two-player'}"
        if game.winner:
            status = game.result_message
        self.ui.text(self.screen, status, 844, 408, ACCENT)
        if not game.winner:
            self.ui.text(self.screen, f"Pinch to place {game.turn}", 844, 443, MUTED, self.ui.small)
        self.ui.text(self.screen, "Press T to switch modes", 844, 474, MUTED, self.ui.small)
        self.tic_ai_button = pygame.Rect(844, 510, 140, 40)
        self.tic_two_player_button = pygame.Rect(994, 510, 142, 40)
        self.ui.button(self.screen, "Play with AI", self.tic_ai_button, game.vs_ai)
        self.ui.button(self.screen, "Two Players", self.tic_two_player_button, not game.vs_ai)

    def _draw_tic_result(self):
        game = self.games["tic"]
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((7, 11, 18, 205))
        self.screen.blit(shade, (0, 0))
        card = pygame.Rect(300, 235, 580, 290)
        rounded(self.screen, card, PANEL_HI, 18, ACCENT)
        title = self.ui.title.render(game.result_message, True, TEXT)
        self.screen.blit(title, title.get_rect(center=(card.centerx, 302)))
        detail = "Score  X " + str(game.scores["X"]) + "   O " + str(game.scores["O"]) + "   Draws " + str(game.scores["draw"])
        subtitle = self.ui.body.render(detail, True, MUTED)
        self.screen.blit(subtitle, subtitle.get_rect(center=(card.centerx, 357)))
        self.result_play_again_rect = pygame.Rect(326, 425, 166, 46)
        self.result_ai_rect = pygame.Rect(506, 425, 166, 46)
        self.result_two_player_rect = pygame.Rect(686, 425, 166, 46)
        self.ui.button(self.screen, "Play Again", self.result_play_again_rect)
        self.ui.button(self.screen, "Play with AI", self.result_ai_rect, game.vs_ai)
        self.ui.button(self.screen, "Two Players", self.result_two_player_rect, not game.vs_ai)

    def _draw_merge(self):
        self.merge_board = pygame.Rect(135, 184, 480, 420)
        game = self.games["merge"]
        colors = {
            "coral": (245, 105, 120),
            "blue": (95, 155, 255),
            "mint": (74, 220, 170),
            "gold": (246, 193, 87),
        }
        for r in range(game.rows):
            for c in range(game.cols):
                color = game.grid[r][c]
                if color:
                    pygame.draw.circle(
                        self.screen,
                        colors[color],
                        (
                            self.merge_board.x + c * 68 + 34,
                            self.merge_board.y + r * 68 + 34,
                        ),
                        25,
                    )
        self.ui.text(self.screen, f"Score  {game.score}", 844, 408, ACCENT)
        self.ui.text(
            self.screen,
            "Move over a dot; pinch a connected group of 2+",
            844,
            443,
            MUTED,
            self.ui.small,
        )

    def _draw_connect(self):
        game = self.games["connect"]
        pts = [
            (
                self.play_area.x + int(x * self.play_area.w),
                self.play_area.y + int(y * self.play_area.h),
            )
            for x, y in game.pattern
        ]
        for i in range(1, game.next_index):
            pygame.draw.line(self.screen, ACCENT, pts[i - 1], pts[i], 5)
        for i, p in enumerate(pts):
            pygame.draw.circle(
                self.screen,
                ACCENT if i == game.next_index and not game.complete else BLUE,
                p,
                18 if i == game.next_index else 12,
            )
        self.ui.text(self.screen, game.last_feedback, 844, 408, ACCENT)
        self.ui.text(
            self.screen,
            f"Pinch the highlighted dot next  •  {game.score} completed",
            844,
            443,
            MUTED,
            self.ui.small,
        )

    def _render_presentation(self):
        enabled = self.presentation.enabled
        self.ui.text(
            self.screen, "Hands-free slide navigation", 64, 174, ACCENT, self.ui.title
        )
        lines = [
            "Swipe left: next slide",
            "Swipe right: previous slide",
            "Move both hands apart: zoom in",
            "Move both hands closer: zoom out",
            "Gestures send configurable keyboard keys to the active app.",
            "Press Space to pause or resume presentation control.",
        ]
        for i, line in enumerate(lines):
            self.ui.text(
                self.screen,
                line,
                76,
                244 + i * 43,
                TEXT if i < 4 else MUTED,
                self.ui.body,
            )
        self.ui.button(
            self.screen,
            "ACTIVE" if enabled else "PAUSED — Space to enable",
            pygame.Rect(835, 368, 278, 54),
            enabled,
        )
        self.ui.text(
            self.screen, self.presentation.message, 850, 449, ACCENT, self.ui.small
        )
        self.ui.text(
            self.screen,
            "Key bindings are in data/settings/settings.json",
            850,
            484,
            MUTED,
            self.ui.small,
        )

    def _render_websites(self):
        self.ui.text(
            self.screen, "Gesture website launcher", 64, 174, ACCENT, self.ui.title
        )
        for i, (gesture, site) in enumerate(self.websites.mappings.items()):
            column = i // 5
            row = i % 5
            x = 78 + column * 510
            y = 230 + row * 72
            self.ui.text(
                self.screen,
                f"{gesture.replace('_',' ').title()}  →  {site.get('name','Website')}",
                x,
                y,
                TEXT,
            )
            self.ui.text(
                self.screen,
                site.get("url", ""),
                x,
                y + 26,
                MUTED,
                self.ui.small,
            )
        self.ui.text(
            self.screen, self.websites.message, 78, 610, ACCENT, self.ui.small
        )
        self.ui.text(
            self.screen,
            "Enter confirms  •  Backspace cancels",
            78,
            642,
            MUTED,
            self.ui.small,
        )
        self.ui.text(
            self.screen,
            "Edit mappings in data/settings/settings.json",
            78,
            674,
            MUTED,
            self.ui.small,
        )

    def _render_mouse(self):
        self.ui.text(self.screen, "Air Mouse", 64, 174, ACCENT, self.ui.title)
        lines = [
            "Move your index fingertip to move the pointer.",
            "Pinch and move to drag; release pinch to release.",
            "Peace sign performs the configured right click.",
            "Space toggles automation. Escape pauses immediately.",
            "PyAutoGUI fail-safe remains enabled at screen corners.",
        ]
        for i, line in enumerate(lines):
            self.ui.text(
                self.screen,
                line,
                76,
                244 + i * 44,
                TEXT if i < 3 else MUTED,
                self.ui.body,
            )
        self.ui.button(
            self.screen,
            "ACTIVE" if self.mouse.enabled else "PAUSED — Space to enable",
            pygame.Rect(835, 368, 278, 54),
            self.mouse.enabled,
        )
        self.ui.text(
            self.screen,
            self.mouse.error[:40],
            850,
            449,
            ACCENT if self.mouse.enabled else MUTED,
            self.ui.small,
        )

    def _render_settings(self):
        self.ui.text(
            self.screen, "Gesture & device settings", 64, 174, ACCENT, self.ui.title
        )
        self.camera_setting_rect = pygame.Rect(76, 240, 550, 58)
        self.mirror_setting_rect = pygame.Rect(76, 318, 550, 58)
        self.confirm_setting_rect = pygame.Rect(76, 396, 550, 58)
        self.ui.button(
            self.screen,
            f"Camera index: {self.settings.data['camera_index']}   (click or ←/→ to reconnect)",
            self.camera_setting_rect,
        )
        self.ui.button(
            self.screen,
            f"Mirror camera: {'On' if self.settings.data['mirror_camera'] else 'Off'}   (click or M to reconnect)",
            self.mirror_setting_rect,
        )
        self.ui.button(
            self.screen,
            f"Confirm website launch: {'On' if self.settings.data['website_confirmation'] else 'Off'}   (click)",
            self.confirm_setting_rect,
        )
        self.ui.text(
            self.screen, "Settings save to data/settings/settings.json", 76, 492, MUTED
        )
        self.ui.text(
            self.screen,
            "Gesture mappings can be edited in that JSON file.",
            76,
            532,
            MUTED,
        )


def main():
    try:
        AirControlApp().run()
    except pygame.error as exc:
        print(f"Could not start the desktop interface: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
