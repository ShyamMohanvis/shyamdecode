import unittest

from PIL import Image, ImageChops

from src.overhaul.brand import BrandIntro, HANDLE, LogoReveal


class LogoRevealTests(unittest.TestCase):
    def test_signal_to_wordmark_has_no_blank_transition_frames(self):
        reveal = LogoReveal()
        for time in (0.0, 0.50, 0.54, 0.62, 0.84, 1.20, 1.75, 2.40):
            with self.subTest(time=time):
                frame = reveal.render(time)
                self.assertEqual(frame.mode, "RGBA")
                self.assertEqual(frame.size, (1080, 1920))
                self.assertIsNotNone(frame.getchannel("A").getbbox())

    def test_every_phone_width_frame_has_visible_artwork(self):
        reveal = LogoReveal(360, 640)
        for frame_index in range(75):
            with self.subTest(frame=frame_index):
                frame = reveal.render(frame_index / 30)
                self.assertIsNotNone(frame.getchannel("A").getbbox())

    def test_lockup_fits_vertical_and_square_safe_areas(self):
        for size in ((1080, 1920), (1080, 1080), (360, 640)):
            with self.subTest(size=size):
                reveal = LogoReveal(*size)
                self.assertGreaterEqual(reveal.word_left, size[0] * 0.05)
                self.assertLessEqual(reveal.word_right, size[0] * 0.95)
                self.assertLessEqual(reveal.tagline_width, size[0] * 0.90)
                self.assertLessEqual(reveal.handle_width, size[0] * 0.90)

    def test_handle_is_separate_and_matches_required_username(self):
        reveal = LogoReveal()
        self.assertEqual(HANDLE, "@shyam.decode")
        self.assertGreater(reveal.handle_y, reveal.tagline_y)

    def test_logo_frames_are_deterministic(self):
        reveal = LogoReveal()
        first = reveal.render(1.43)
        second = reveal.render(1.43)
        self.assertIsNone(ImageChops.difference(first, second).getbbox())

    def test_final_lockup_holds_without_motion(self):
        reveal = LogoReveal()
        self.assertIsNone(
            ImageChops.difference(reveal.render(2.25), reveal.render(2.40)).getbbox()
        )

    def test_brand_intro_does_not_replace_the_opening_frame(self):
        background = Image.new("RGB", (1080, 1920), (11, 16, 34))
        before = background.copy()
        result = BrandIntro().draw(background, 0.4)
        self.assertIs(result, background)
        self.assertIsNotNone(ImageChops.difference(before, result).getbbox())


if __name__ == "__main__":
    unittest.main()
