import unittest
from unittest.mock import patch

from modes.website_launcher import WebsiteLauncher
from modes.presentation import PresentationController


class ModeTests(unittest.TestCase):
    def test_website_pose_does_not_relaunch_while_held(self):
        mapping = {"fist": {"name": "Example", "url": "https://example.com"}}
        launcher = WebsiteLauncher(mapping, confirmation=False)
        with patch(
            "modes.website_launcher.webbrowser.open", return_value=True
        ) as open_site, patch(
            "modes.website_launcher.time.monotonic", side_effect=[10, 11, 12, 16, 16]
        ):
            launcher.update("fist")
            launcher.update("fist")
            launcher.update("none")
            launcher.update("fist")
            launcher.update("none")
            launcher.update("fist")
        self.assertEqual(open_site.call_count, 2)

    def test_presentation_is_paused_until_explicitly_enabled(self):
        controller = PresentationController()
        self.assertIsNone(controller.update("swipe_left"))
        controller.toggle()
        self.assertTrue(controller.enabled)


if __name__ == "__main__":
    unittest.main()
