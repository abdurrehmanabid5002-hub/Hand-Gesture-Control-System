import unittest
from types import SimpleNamespace

from core.gesture_engine import GestureEngine
from core.gesture_smoother import GestureSmoother, PointSmoother


def landmarks(pinch=False, pose="fist"):
    # Rough normalized hand geometry, sufficient for rule classifier unit tests.
    pts = [(0.5, 0.9)] * 21
    for base, middle, pip, tip, dx in (
        (5, 6, 7, 8, -0.12),
        (9, 10, 11, 12, -0.04),
        (13, 14, 15, 16, 0.04),
        (17, 18, 19, 20, 0.12),
    ):
        pts[base] = (0.5 + dx, 0.62)
        pts[middle] = (0.5 + dx, 0.5)
        pts[pip] = (0.5 + dx, 0.42)
        pts[tip] = (
            0.5 + dx,
            (
                0.35
                if pose in ("open_palm", "peace", "index")
                and (pose != "peace" or base in (5, 9))
                and (pose != "index" or base == 5)
                else 0.56
            ),
        )
    pts[1] = (0.43, 0.76)
    pts[2] = (0.43, 0.72)
    pts[3] = (0.43, 0.68)
    pts[4] = (0.42, 0.67)
    if pose == "open_palm":
        pts[4] = (0.39, 0.67)
    if pinch:
        pts[4] = (0.5, 0.34)
        pts[8] = (0.51, 0.34)
    return [SimpleNamespace(x=x, y=y) for x, y in pts]


class GestureTests(unittest.TestCase):
    def test_pinch_classified(self):
        self.assertEqual(GestureEngine.static_pose(landmarks(True))[0], "pinch")

    def test_fist_classified(self):
        self.assertEqual(GestureEngine.static_pose(landmarks(False, "fist"))[0], "fist")

    def test_open_palm_classified(self):
        self.assertEqual(
            GestureEngine.static_pose(landmarks(False, "open_palm"))[0], "open_palm"
        )

    def test_peace_classified(self):
        self.assertEqual(
            GestureEngine.static_pose(landmarks(False, "peace"))[0], "peace"
        )

    def test_index_classified(self):
        self.assertEqual(
            GestureEngine.static_pose(landmarks(False, "index"))[0], "index"
        )

    def test_gesture_requires_stability(self):
        smoother = GestureSmoother(window=5, stable_count=3)
        self.assertEqual(smoother.update("peace"), "none")
        self.assertEqual(smoother.update("peace"), "none")
        self.assertEqual(smoother.update("peace"), "peace")

    def test_point_smoothing(self):
        smoother = PointSmoother(0.5)
        self.assertEqual(smoother.update((0, 0)), (0, 0))
        self.assertEqual(smoother.update((1, 1)), (0.5, 0.5))

    def test_adaptive_smoother_follows_fast_motion_quickly(self):
        smoother = PointSmoother(0.4, adaptive=True)
        smoother.update((0, 0))
        result = smoother.update((0.4, 0.4))
        self.assertGreater(result[0], 0.3)

    def test_swipe_is_returned_as_a_short_motion_event(self):
        engine = GestureEngine()
        hand = lambda x: [SimpleNamespace(x=x, y=0.5) for _ in range(21)]
        state = None
        for frame in range(7):
            state = engine.update(
                [{"landmarks": hand(0.2 + frame * 0.06), "label": "Right"}],
                now=frame * 0.05,
            )
        self.assertEqual(state["gesture"], "swipe_right")

    def test_two_hand_separation_triggers_zoom_in(self):
        engine = GestureEngine()
        hand = lambda x: [SimpleNamespace(x=x, y=0.5) for _ in range(21)]
        state = None
        for frame in range(6):
            gap = frame * 0.012
            state = engine.update(
                [
                    {"landmarks": hand(0.35 - gap), "label": "Left"},
                    {"landmarks": hand(0.65 + gap), "label": "Right"},
                ],
                now=frame * 0.05,
            )
        self.assertEqual(state["gesture"], "zoom_in")


if __name__ == "__main__":
    unittest.main()
