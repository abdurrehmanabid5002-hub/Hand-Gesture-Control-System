"""Basic camera worker lifecycle checks that do not require a physical webcam."""

import unittest
from core.camera import CameraWorker


class CameraWorkerTests(unittest.TestCase):
    def test_snapshot_shape_before_start(self):
        worker = CameraWorker()
        frame, hands, error = worker.snapshot()
        self.assertIsNone(frame)
        self.assertEqual(hands, [])
        self.assertIn("Starting", error)

    def test_stop_without_start_is_safe(self):
        CameraWorker().stop()


if __name__ == "__main__":
    unittest.main()
