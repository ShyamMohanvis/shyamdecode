import unittest
from PIL import Image, ImageDraw
from src.rendering.viral_motion_engine import (
    ease_out_cubic, ease_in_out_cubic, ease_out_back,
    ease_enter, ease_move, ease_exit, ease_linear,
    frames_from_ms, progress_at_frame, get_safe_zone,
    draw_grid_background, draw_micro_caption,
    draw_line_highlight, draw_editorial_code_diff,
    draw_editorial_proof_box, draw_editorial_focus_mask,
    draw_spline_retention_card, draw_radial_sunburst,
    draw_claude_asterisk, W_DEFAULT, H_DEFAULT
)

class ViralMotionEngineTests(unittest.TestCase):
    def test_easing_boundaries(self):
        for fn in [ease_out_cubic, ease_in_out_cubic, ease_out_back,
                   ease_enter, ease_move, ease_exit, ease_linear]:
            self.assertAlmostEqual(fn(0.0), 0.0, places=2)
            self.assertAlmostEqual(fn(1.0), 1.0, places=2)

    def test_v2_editorial_tokens(self):
        # enter should decelerate on arrival: midpoint > 0.5
        self.assertGreater(ease_enter(0.5), 0.75)
        # exit should accelerate away: midpoint < 0.5
        self.assertLess(ease_exit(0.5), 0.45)
        # linear is exact
        self.assertAlmostEqual(ease_linear(0.5), 0.5, places=4)

        # frames_from_ms
        self.assertEqual(frames_from_ms(1000, 30), 30)
        self.assertEqual(frames_from_ms(500, 30), 15)
        self.assertEqual(frames_from_ms(120, 30), 4)

        # progress_at_frame
        self.assertEqual(progress_at_frame(10, 10, 20, "enter"), 0.0)
        self.assertEqual(progress_at_frame(30, 10, 20, "enter"), 1.0)
        self.assertAlmostEqual(progress_at_frame(20, 10, 20, "linear"), 0.5, places=2)

    def test_safe_zone_bounds(self):
        sz = get_safe_zone(720, 1280)
        self.assertEqual(sz["top"], int(1280 * 0.14))
        self.assertEqual(sz["bottom"], int(1280 * 0.65))
        self.assertEqual(sz["left"], int(720 * 0.06))
        self.assertEqual(sz["right"], int(720 * 0.88))
        self.assertGreater(sz["width"], 500)
        self.assertGreater(sz["height"], 600)

    def test_grid_and_caption_render(self):
        im = Image.new("RGBA", (W_DEFAULT, H_DEFAULT), (10, 12, 18, 255))
        draw_grid_background(im)
        d = ImageDraw.Draw(im, "RGBA")
        draw_micro_caption(d, "find out why your reel ", "flopped", y=145)
        draw_line_highlight(d, 100, 200, 500, 0.75)
        self.assertEqual(im.size, (720, 1280))

    def test_editorial_code_and_proof(self):
        im = Image.new("RGBA", (W_DEFAULT, H_DEFAULT), (10, 12, 18, 255))
        code = [
            "def calculate_retention(views, drops):",
            "    # assert drop points",
            "    assert drops[0] < views * 0.2",
            "    return True"
        ]
        draw_editorial_code_diff(im, 48, 250, 624, 220, code, highlight_idx=2, highlight_progress=1.0)
        draw_editorial_proof_box(im, 48, 500, 624, 110, "ASSERTION PASSED", "42 assertions verified in 0.18s", is_passing=True)
        draw_editorial_focus_mask(im, 360, 400, radius=250, strength=0.4)
        self.assertEqual(im.mode, "RGBA")

    def test_spline_retention_graphs(self):
        im = Image.new("RGBA", (W_DEFAULT, H_DEFAULT), (10, 12, 18, 255))
        # Top hold curve
        draw_spline_retention_card(im, 268, 230, 684, 570, is_flopped=False, progress=1.0)
        # Bottom flopped curve with question mark badge
        draw_spline_retention_card(im, 268, 610, 684, 950, is_flopped=True, progress=1.0, question_pop=1.0)
        self.assertEqual(im.mode, "RGBA")

    def test_sunburst_and_asterisk(self):
        im = Image.new("RGBA", (W_DEFAULT, H_DEFAULT), (8, 10, 15, 255))
        draw_radial_sunburst(im, 360, 560, angle_deg=15.0)
        draw_claude_asterisk(im, 360, 560, scale=1.0)
        self.assertEqual(im.size, (720, 1280))

if __name__ == "__main__":
    unittest.main()
