"""Sequence-based dot connecting puzzle."""

import math


class ConnectDots:
    def __init__(self):
        self.score = 0
        self.reset()

    def reset(self):
        self.pattern = [
            (0.18, 0.22),
            (0.5, 0.15),
            (0.82, 0.24),
            (0.72, 0.52),
            (0.82, 0.8),
            (0.5, 0.72),
            (0.18, 0.8),
            (0.28, 0.52),
        ]
        self.next_index = 0
        self.complete = False
        self.last_feedback = "Pinch each glowing dot in order"

    def select(self, position, radius=0.09):
        if self.complete or position is None:
            return False
        target = self.pattern[self.next_index]
        if math.dist(position, target) <= radius:
            self.next_index += 1
            if self.next_index == len(self.pattern):
                self.complete = True
                self.score += 1
                self.last_feedback = "Pattern complete!"
            else:
                self.last_feedback = f"Connected {self.next_index}/{len(self.pattern)}"
            return True
        self.last_feedback = "Move closer to the highlighted dot"
        return False
