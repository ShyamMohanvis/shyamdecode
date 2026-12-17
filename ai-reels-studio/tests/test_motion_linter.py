import json
import subprocess as sp
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINTER = ROOT / "tools" / "lint-motion.mjs"
PROD_MANIFEST = ROOT / "production" / "scene-manifest.json"

class MotionLinterIntegrationTests(unittest.TestCase):
    def test_production_manifest_and_src_pass(self):
        """Production manifest and src directory must pass motion preflight cleanly."""
        res = sp.run(["node", str(LINTER), str(PROD_MANIFEST), str(ROOT / "src")],
                     cwd=str(ROOT), capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"Linter failed:\n{res.stdout}\n{res.stderr}")
        self.assertIn("PREFLIGHT_PASS", res.stdout)
        self.assertEqual(res.stderr.strip(), "")

    def test_banned_effect_blocked(self):
        """Manifest with banned effect (e.g. 'bounce') must be blocked."""
        manifest = {
            "rules_version": "2.0",
            "fps": 30,
            "width": 1080,
            "height": 1920,
            "scenes": [
                {
                    "id": "s01-banned",
                    "type": "real_demo",
                    "claim": "Testing banned effect",
                    "viewer_takeaway": "Must be caught",
                    "evidence": "verified_demo",
                    "source_ref": "some/path.mp4",
                    "safe_zone_profile": "ig_reels",
                    "duration_frames": 60,
                    "readable_hold_ms": 1000,
                    "motion_justification": "Test justification",
                    "events": [
                        {
                            "id": "evt-bounce",
                            "purpose": "Banned bounce",
                            "object_id": "card-1",
                            "effect": "bounce",
                            "start_frame": 0,
                            "duration_frames": 10
                        }
                    ]
                }
            ]
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(manifest, f)
            temp_path = f.name
        try:
            res = sp.run(["node", str(LINTER), temp_path],
                         cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            self.assertIn("banned generic effect: bounce", res.stderr)
            self.assertIn("BLOCKED (preflight)", res.stdout)
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_missing_v2_version_blocked(self):
        """Manifest without rules_version: 2.0 must be blocked."""
        manifest = {
            "rules_version": "1.0",
            "fps": 30,
            "width": 1080,
            "height": 1920,
            "scenes": []
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(manifest, f)
            temp_path = f.name
        try:
            res = sp.run(["node", str(LINTER), temp_path],
                         cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            self.assertIn('rules_version must equal "2.0"', res.stderr)
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_forbidden_math_random_in_source_blocked(self):
        """Source directory containing unseeded Math.random() must be blocked."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "bad_anim.ts"
            bad_file.write_text("export const rand = Math.random();\n", encoding="utf-8")
            res = sp.run(["node", str(LINTER), str(PROD_MANIFEST), tmp_dir],
                         cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(res.returncode, 1)
            self.assertIn("forbidden/needs-exception in render path: unseeded Math.random()", res.stderr)

if __name__ == "__main__":
    unittest.main()
