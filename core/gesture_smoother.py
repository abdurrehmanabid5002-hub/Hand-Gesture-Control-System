"""Temporal smoothing for categorical gestures and point coordinates."""

from collections import Counter, deque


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
    def __init__(self, alpha: float = 0.35):
        self.alpha = max(0.01, min(1.0, alpha))
        self.value = None

    def update(self, point):
        if self.value is None:
            self.value = tuple(point)
        else:
            self.value = tuple(
                self.alpha * p + (1 - self.alpha) * old
                for p, old in zip(point, self.value)
            )
        return self.value

    def reset(self):
        self.value = None
