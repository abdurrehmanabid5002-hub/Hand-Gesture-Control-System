"""Temporal smoothing for categorical gestures and point coordinates."""

from collections import Counter, deque
import math


class GestureSmoother:
    def __init__(self, window: int = 7, stable_count: int = 5):
        self.samples = deque(maxlen=window)
        self.stable_count = stable_count

    def update(self, gesture: str) -> str:
        self.samples.append(gesture)
        if not self.samples:
            return "none"
        name, count = Counter(self.samples).most_common(1)[0]
        return name if count >= self.stable_count else "none"


class PointSmoother:
    def __init__(self, alpha: float = 0.35, adaptive: bool = False):
        self.alpha = max(0.01, min(1.0, alpha))
        self.adaptive = adaptive
        self.value = None

    def update(self, point):
        if self.value is None:
            self.value = tuple(point)
        else:
            alpha = self.alpha
            if self.adaptive:
                movement = math.dist(point, self.value)
                if movement < 0.025:
                    alpha = max(0.12, self.alpha * 0.5)
                elif movement > 0.12:
                    alpha = min(0.88, self.alpha + 0.38)
                else:
                    progress = (movement - 0.025) / (0.12 - 0.025)
                    alpha = self.alpha * 0.5 + progress * self.alpha * 0.5
            self.value = tuple(
                alpha * p + (1 - alpha) * old
                for p, old in zip(point, self.value)
            )
        return self.value

    def reset(self):
        self.value = None
