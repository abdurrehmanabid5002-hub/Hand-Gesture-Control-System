"""Small, dependency-light helpers for MediaPipe normalized landmarks."""

from __future__ import annotations

import math
from typing import Sequence


def point(landmarks: Sequence, index: int) -> tuple[float, float]:
    item = landmarks[index]
    return float(item.x), float(item.y)


def distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def hand_center(landmarks: Sequence) -> tuple[float, float]:
    # Palm center is more stable than the wrist during rotation.
    indices = (0, 5, 9, 13, 17)
    return (
        sum(landmarks[i].x for i in indices) / len(indices),
        sum(landmarks[i].y for i in indices) / len(indices),
    )


def finger_extensions(
    landmarks: Sequence, handedness: str = "Right"
) -> dict[str, bool]:
    """Estimate extended fingers using fingertip-vs-joint distances.

    This is orientation tolerant for the four fingers. Thumb extension uses
    handedness to compare its tip against the inner thumb joint on x.
    """
    names = ("index", "middle", "ring", "pinky")
    result = {}
    wrist = point(landmarks, 0)
    for name, tip, pip in zip(names, (8, 12, 16, 20), (6, 10, 14, 18)):
        result[name] = (
            distance(point(landmarks, tip), wrist)
            > distance(point(landmarks, pip), wrist) * 1.12
        )
    thumb_tip, thumb_ip = point(landmarks, 4), point(landmarks, 3)
    result["thumb"] = (
        thumb_tip[0] < thumb_ip[0] - 0.025
        if handedness.lower() == "right"
        else thumb_tip[0] > thumb_ip[0] + 0.025
    )
    return result


def pinch_distance(landmarks: Sequence) -> float:
    return distance(point(landmarks, 4), point(landmarks, 8))
