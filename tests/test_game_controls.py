import unittest
import pygame

from main import AirControlApp, WINDOW_SIZE
from modes.games.tic_tac_toe import TicTacToe
from modes.games.dot_merge import DotMerge
from modes.games.connect_dots import ConnectDots


class PinchGameControlTests(unittest.TestCase):
    def make_app(self, game_name, point):
        app = AirControlApp.__new__(AirControlApp)
        app.mode = "games"
        app.game_name = game_name
        app.games = {"tic": TicTacToe(False), "merge": DotMerge(), "connect": ConnectDots()}
        app.hands = [{"label": "Right"}]
        app.latest_state = {
            "positions": {"Right": point},
            "poses": {"Right": "pinch"},
            "fingers": {"Right": {"index": False}},
        }
        app.last_pinch = False
        app.play_area = pygame.Rect(44, 137, 760, 510)
        app.point_smoother = type("Smoother", (), {"update": staticmethod(lambda p: p)})()
        return app

    def test_pinch_places_tic_tac_toe_mark(self):
        center = (424 / WINDOW_SIZE[0], 396 / WINDOW_SIZE[1])
        app = self.make_app("tic", center)
        app._update_modes()
        self.assertEqual(app.games["tic"].board[4], "X")

    def test_pinch_clears_dot_merge_group(self):
        point = (375 / WINDOW_SIZE[0], 394 / WINDOW_SIZE[1])
        app = self.make_app("merge", point)
        app.games["merge"].grid = [["blue"] * 7 for _ in range(6)]
        app._update_modes()
        self.assertEqual(sum(cell is None for row in app.games["merge"].grid for cell in row), 42)

    def test_pinch_connects_next_pattern_dot(self):
        game = ConnectDots()
        point = (
            (44 + game.pattern[0][0] * 760) / WINDOW_SIZE[0],
            (137 + game.pattern[0][1] * 510) / WINDOW_SIZE[1],
        )
        app = self.make_app("connect", point)
        app._update_modes()
        self.assertEqual(app.games["connect"].next_index, 1)


if __name__ == "__main__": unittest.main()
