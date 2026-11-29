import unittest

from modes.air_writer import AirWriter


class AirWriterGestureTests(unittest.TestCase):
    def test_open_palm_clears_after_hold_and_only_once(self):
        writer = AirWriter(size=(40, 40))
        writer.update((0.5, 0.5), True)
        self.assertGreater(writer.surface.get_at((20, 20)).a, 0)
        self.assertFalse(writer.update_clear_gesture(True, 1.0))
        self.assertFalse(writer.update_clear_gesture(True, 1.64))
        self.assertTrue(writer.update_clear_gesture(True, 1.66))
        self.assertEqual(writer.surface.get_at((20, 20)).a, 0)
        self.assertFalse(writer.update_clear_gesture(True, 2.0))

    def test_open_palm_must_be_released_before_next_clear(self):
        writer = AirWriter(size=(40, 40))
        self.assertFalse(writer.update_clear_gesture(True, 1.0))
        self.assertFalse(writer.update_clear_gesture(False, 1.2))
        self.assertFalse(writer.update_clear_gesture(True, 1.3))
        self.assertTrue(writer.update_clear_gesture(True, 2.0))


if __name__ == "__main__":
    unittest.main()
