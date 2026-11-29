"""Tic-Tac-Toe state machine with an unbeatable basic minimax opponent."""

WIN_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


class TicTacToe:
    def __init__(self, vs_ai=True):
        self.vs_ai = vs_ai
        self.scores = {"X": 0, "O": 0, "draw": 0}
        self.reset()

    def reset(self):
        self.board = [""] * 9
        self.turn = "X"
        self.winner = None

    @property
    def result_message(self):
        if self.winner == "draw":
            return "It's a draw!"
        if self.winner not in ("X", "O"):
            return ""
        if self.vs_ai:
            return "You win!" if self.winner == "X" else "AI wins!"
        return f"Player {self.winner} wins!"

    def play(self, cell):
        if self.winner or not 0 <= cell < 9 or self.board[cell]:
            return False
        self.board[cell] = self.turn
        self._check()
        if not self.winner:
            self.turn = "O" if self.turn == "X" else "X"
        return True

    def _check(self):
        for line in WIN_LINES:
            if (
                self.board[line[0]]
                and self.board[line[0]] == self.board[line[1]] == self.board[line[2]]
            ):
                self.winner = self.board[line[0]]
                self.scores[self.winner] += 1
                return
        if all(self.board):
            self.winner = "draw"
            self.scores["draw"] += 1

    def ai_move(self):
        if not self.vs_ai or self.turn != "O" or self.winner:
            return
        _, cell = self._minimax(self.board[:], "O")
        if cell is not None:
            self.play(cell)

    def _minimax(self, board, player):
        for line in WIN_LINES:
            if board[line[0]] and board[line[0]] == board[line[1]] == board[line[2]]:
                return (10 if board[line[0]] == "O" else -10), None
        if all(board):
            return 0, None
        options = []
        for i, value in enumerate(board):
            if not value:
                board[i] = player
                score, _ = self._minimax(board, "X" if player == "O" else "O")
                board[i] = ""
                options.append((score, i))
        return max(options) if player == "O" else min(options)
