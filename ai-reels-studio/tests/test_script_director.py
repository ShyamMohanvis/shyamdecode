import unittest
from pathlib import Path

from src.director import (
    build_custom_film_html,
    compute_dhash,
    direct_script,
    lint_and_render_html,
    load_library,
    retrieve_techniques,
)


class ScriptDirectorTests(unittest.TestCase):
    def test_library_compact_and_selective(self):
        lib = load_library()
        self.assertGreaterEqual(len(lib["techniques"]), 10)
        self.assertEqual(lib["brand_style_lock"], "SHYAM_HYBRID_NAVY_KALLAWAY")
        res = retrieve_techniques("cli_execution", limit=2)
        self.assertLessEqual(len(res), 2)

    def test_semantic_plan_extracts_entities_without_forced_templates(self):
        chunks = [
            {"id": "01_hook", "start": 0.0, "end": 4.8, "text": "Video edit karne ke liye Premiere kholna band karo — Claude khud FFmpeg chalata hai!"},
            {"id": "02_cli", "start": 4.8, "end": 10.2, "text": "Ek command run karo aur silence trim, loudnorm aur captions auto-render ho jaate hain."},
            {"id": "03_cta", "start": 10.2, "end": 14.0, "text": "FFmpeg skill chahiye toh comment karo FFMPEG!"},
        ]
        plan = direct_script("ep034_ffmpeg_skill", chunks)
        self.assertEqual(plan["schema"], "sd_semantic_plan/3.0")
        self.assertEqual(plan["brand_style"], "SHYAM_HYBRID_NAVY_KALLAWAY")
        self.assertNotIn("archetype_id", plan)
        self.assertEqual(plan["beats"][1]["semantic_intent"], "cli_execution")
        self.assertEqual(plan["beats"][2]["entities"]["cta_keyword"], "FFMPEG")

    def test_custom_html_harness_renders_and_passes_lint(self):
        tmp_dir = Path(r"d:\AI Reel\experimental\bench_v3\_test_harness")
        h1 = build_custom_film_html(
            "test_custom",
            6.0,
            '<div style="padding:180px 60px;"><div class="ref-sans">Custom Scene</div></div>',
            'M.mark(90,"cut","mid"); const fx={_v:0}; Object.defineProperty(fx,"t",{get(){return this._v},set(v){this._v=v;}}); M.tl.fromTo(fx,{t:0},{t:6,duration:6,ease:"none"},0);',
        )
        res = lint_and_render_html("test_custom", h1, tmp_dir, render_video=False)
        self.assertTrue(res["lint_passed"])

    def test_dhash_helper(self):
        p1 = Path(r"d:\AI Reel\experimental\ep031_markitdown_kallaway\look\sheet.jpg")
        if p1.exists():
            h1 = compute_dhash(str(p1))
            self.assertEqual(len(h1), 16)
