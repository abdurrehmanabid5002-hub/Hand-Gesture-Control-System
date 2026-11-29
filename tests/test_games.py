import unittest
from modes.games.tic_tac_toe import TicTacToe
from modes.games.dot_merge import DotMerge
from modes.games.connect_dots import ConnectDots


class GameTests(unittest.TestCase):
    def test_tic_tac_toe_win_and_score(self):
        g = TicTacToe(vs_ai=True)
        for cell in (0, 3, 1, 4, 2):
            g.play(cell)
        self.assertEqual(g.winner, "X")
        self.assertEqual(g.scores["X"], 1)
        self.assertEqual(g.result_message, "You win!")

    def test_tic_tac_toe_two_player_winner_message(self):
        g = TicTacToe(vs_ai=False)
        for cell in (0, 3, 1, 4, 2):
            g.play(cell)
        self.assertEqual(g.result_message, "Player X wins!")

    def test_tic_tac_toe_draw_message(self):
        g = TicTacToe(vs_ai=False)
        for cell in (0, 1, 2, 4, 3, 5, 7, 6, 8):
            g.play(cell)
        self.assertEqual(g.winner, "draw")
        self.assertEqual(g.result_message, "It's a draw!")

    def test_tic_tac_toe_ai_takes_winning_move(self):
        g = TicTacToe()
        g.board = ["O", "O", "", "X", "X", "", "", "", ""]
        g.turn = "O"
        g.ai_move()
        self.assertEqual(g.winner, "O")

    def test_dot_merge_clears_connected_group(self):
        g = DotMerge(rows=2, cols=2)
        g.grid = [["blue", "blue"], ["coral", "mint"]]
        self.assertEqual(g.select(0, 0), 2)
        self.assertEqual(g.score, 2)

    def test_dot_merge_empty_cell_does_not_score(self):
        g = DotMerge(rows=2, cols=2)
        g.grid = [[None, None], [None, "blue"]]
        self.assertEqual(g.select(0, 0), 0)
        self.assertEqual(g.score, 0)

    def test_connect_dots_sequence(self):
        g = ConnectDots()
        for point in g.pattern:
            self.assertTrue(g.select(point))
        self.assertTrue(g.complete)
        self.assertEqual(g.score, 1)


if __name__ == "__main__":
    unittest.main()
