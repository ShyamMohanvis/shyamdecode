import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from scripts.audit_and_fix_skills import compute_folder_hash

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"
LOCK_FILE = ROOT / "skills-lock.json"

class SkillsIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SKILLS_DIR.exists(), f"Skills dir missing at {SKILLS_DIR}")
        self.assertTrue(LOCK_FILE.exists(), f"Lock file missing at {LOCK_FILE}")
        with open(LOCK_FILE, "r", encoding="utf-8") as f:
            self.lock_data = json.load(f)

    def test_skills_count_is_88(self):
        folders = [f for f in SKILLS_DIR.iterdir() if f.is_dir()]
        self.assertEqual(len(folders), 88, f"Expected 88 skills, found {len(folders)}")
        self.assertEqual(self.lock_data.get("skills_count"), 88)
        self.assertEqual(len(self.lock_data.get("skills", {})), 88)

    def test_every_skill_has_valid_frontmatter(self):
        for folder in SKILLS_DIR.iterdir():
            if not folder.is_dir():
                continue
            skill_md = folder / "SKILL.md"
            self.assertTrue(skill_md.exists(), f"Missing SKILL.md in {folder.name}")
            content = skill_md.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---"), f"{folder.name}/SKILL.md does not start with frontmatter")
            
            # Check presence in lock file
            self.assertIn(folder.name, self.lock_data["skills"], f"{folder.name} not registered in skills-lock.json")
            entry = self.lock_data["skills"][folder.name]
            self.assertTrue(entry.get("name"), f"{folder.name} has empty name in lock")
            self.assertTrue(entry.get("description"), f"{folder.name} has empty description in lock")
            self.assertTrue(entry.get("computedHash"), f"{folder.name} missing computedHash")

    def test_no_git_or_cache_bloat_in_skills(self):
        for folder in SKILLS_DIR.iterdir():
            if not folder.is_dir():
                continue
            git_dir = folder / ".git"
            self.assertFalse(git_dir.exists(), f"Found forbidden .git dir in {folder.name}")

    def test_shyam_routes_and_resource_paths(self):
        instructions = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        expected = {
            "shyam-audio-editor", "shyam-motion-director", "shyam-reference-motion",
            "shyam-self-improving", "shyam-self-repairing",
            "shyam-release-gate", "shyam-reels-scripting", "shyam-sound-qa", "shyam-visual-qa",
        }
        routes = re.findall(r"\[(shyam-[\w-]+)\]\(([^)]+)\)", instructions)
        self.assertCountEqual([name for name, _ in routes], expected)
        for name, target in routes:
            with self.subTest(skill=name):
                definition = ROOT / target
                self.assertEqual(definition.resolve(), SKILLS_DIR / name / "SKILL.md")
                content = definition.read_text(encoding="utf-8")
                opening, metadata, _ = content.split("---", 2)
                self.assertEqual(opening, "")
                self.assertRegex(metadata, rf"(?m)^name: {name}$")
                self.assertRegex(metadata, r'(?m)^description: [^\n]+$')
                for reference in re.findall(r"\]\((references/[^)]+)\)", content):
                    self.assertTrue((definition.parent / reference).is_file(), reference)

    def test_lock_hashes_match_installed_resources(self):
        folders = {path.name for path in SKILLS_DIR.iterdir() if path.is_dir()}
        self.assertEqual(folders, self.lock_data["skills"].keys())
        for name, entry in self.lock_data["skills"].items():
            with self.subTest(skill=name):
                self.assertEqual(compute_folder_hash(SKILLS_DIR / name), entry["computedHash"])

    def test_no_blender_or_image_generation_skills(self):
        forbidden_terms = ["blender", "midjourney", "flux", "stable-diffusion"]
        for sname in self.lock_data.get("skills", {}):
            for term in forbidden_terms:
                self.assertNotIn(term, sname.lower(), f"Forbidden skill name found: {sname}")

    def test_key_motion_code_skills_installed(self):
        key_skills = [
            "kinetic-typography",
            "caption-animation",
            "countdown-video",
            "remotion-video",
            "javascript-animation",
            "soundtrack",
            "manim",
            "threejs-animation",
            "shader-glsl",
            "particle-system",
            "gsap-web",
            "svg-animation",
            "chart-animation",
            "diagram-animation",
            "beat-sync-editing"
        ]
        for ks in key_skills:
            self.assertIn(ks, self.lock_data.get("skills", {}), f"Missing motion skill: {ks}")

    def test_instagram_tools_operational(self):
        # 1. hookscore.py execution & output
        hookscore_py = SKILLS_DIR / "ig-reel" / "hookscore.py"
        self.assertTrue(hookscore_py.exists())
        res = subprocess.run(
            [sys.executable, str(hookscore_py), "--hook", "This free Claude Code plugin explains why your last reel flopped"],
            capture_output=True,
            text=True
        )
        self.assertEqual(res.returncode, 0, f"hookscore.py failed: {res.stderr}")
        self.assertIn("HOOK SCORE", res.stdout)
        self.assertIn("STRONG", res.stdout)

        # 2. detect.py execution & output
        detect_py = SKILLS_DIR / "ig-human" / "detect.py"
        self.assertTrue(detect_py.exists())
        res = subprocess.run(
            [sys.executable, str(detect_py), "-"],
            input="This is an authentic real sentence from my production test.",
            capture_output=True,
            text=True
        )
        self.assertIn("AI DETECTION PANEL", res.stdout)

        # 3. caption.py execution & output
        caption_py = SKILLS_DIR / "ig-caption" / "caption.py"
        self.assertTrue(caption_py.exists())
        sample_caption = "Why your last reel flopped.\n\nHere is what nobody tells you about watch time.\n\nComment GROW and I will DM you the code."
        res = subprocess.run(
            [sys.executable, str(caption_py), "-"],
            input=sample_caption,
            capture_output=True,
            text=True
        )
        self.assertIn("CAPTION LINT", res.stdout)

if __name__ == "__main__":
    unittest.main()
