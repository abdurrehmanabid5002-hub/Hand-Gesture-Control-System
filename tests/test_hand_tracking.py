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

    def test_camera_tries_second_backend_after_first_fails(self):
        class FakeCapture:
            def __init__(self, index, backend):
                self.index, self.backend = index, backend
                self.released = False

            def isOpened(self):
                return self.backend == FakeCV2.CAP_MSMF

            def set(self, *_args):
                return True

            def read(self):
                return True, object()

            def release(self):
                self.released = True

        class FakeCV2:
            CAP_DSHOW, CAP_MSMF, CAP_ANY = 1, 2, 0
            CAP_PROP_FRAME_WIDTH = 3
            CAP_PROP_FRAME_HEIGHT = 4
            CAP_PROP_FPS = 5
            CAP_PROP_BUFFERSIZE = 6
            def __init__(self): self.attempts = []
            def VideoCapture(self, index, backend):
                self.attempts.append((index, backend))
                return FakeCapture(index, backend)

        fake_cv2 = FakeCV2()
        worker = CameraWorker(camera_index=0)
        capture = worker._open_capture(fake_cv2)
        self.assertIsNotNone(capture)
        self.assertEqual(
            fake_cv2.attempts[:3],
            [(0, FakeCV2.CAP_ANY), (0, FakeCV2.CAP_DSHOW), (0, FakeCV2.CAP_MSMF)],
        )
        self.assertIs(worker.snapshot()[0], worker._first_frame)


if __name__ == "__main__":
    unittest.main()
