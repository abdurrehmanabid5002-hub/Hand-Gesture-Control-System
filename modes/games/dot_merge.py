"""Same-color orthogonal cluster clearing game."""

import random


class DotMerge:
    COLORS = ("coral", "blue", "mint", "gold")

    def __init__(self, rows=6, cols=7):
        self.rows, self.cols = rows, cols
        self.score = 0
        self.reset()

    def reset(self):
        self.grid = [
            [random.choice(self.COLORS) for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

    def group(self, row, col):
        color = self.grid[row][col]
        if color is None:
            return set()
        found, stack = set(), [(row, col)]
        while stack:
            r, c = stack.pop()
            if (
                (r, c) in found
                or not (0 <= r < self.rows and 0 <= c < self.cols)
                or self.grid[r][c] != color
            ):
                continue
            found.add((r, c))
            stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
        return found

    def select(self, row, col):
        cells = self.group(row, col)
        if len(cells) < 2:
            return 0
        self.score += len(cells) * (len(cells) - 1)
        for r, c in cells:
            self.grid[r][c] = None
        for c in range(self.cols):
            values = [
                self.grid[r][c] for r in range(self.rows) if self.grid[r][c] is not None
            ]
            values = [None] * (self.rows - len(values)) + values
            for r in range(self.rows):
                self.grid[r][c] = values[r]
        return len(cells)
