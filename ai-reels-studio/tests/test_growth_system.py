import tempfile
import unittest
from pathlib import Path

from src.distribution.diagnostics import AnalyticsDiagnostics, ExperimentLogManager
from src.distribution.hook_optimizer import HookCandidate, HookOptimizer
from src.distribution.research_engine import (
    SocialReferenceEntry,
    TechnicalFactVerification,
    TopicOpportunityEngine,
)


class GrowthSystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_topic_opportunity_engine_ranking(self):
        engine = TopicOpportunityEngine()
        c1 = engine.evaluate_candidate(
            topic_id="idea_1",
            title="Local LLM Inference with Ollama",
            summary="Run open models locally",
            ratings={
                "audience_relevance": "HIGH",
                "search_intent": "HIGH",
                "timeliness": "HIGH",
                "practical_usefulness": "HIGH",
                "visual_demonstration": "HIGH",
                "shareability": "HIGH",
                "evidence_strength": "HIGH",
                "production_feasibility": "HIGH",
                "follow_up_resource": "HIGH",
            },
            rationale={"general": "High demand among developers"},
            resource_concept="Ollama Model Setup Cheatsheet",
        )
        c2 = engine.evaluate_candidate(
            topic_id="idea_2",
            title="Obscure Niche Library",
            summary="Small tool with limited audience",
            ratings={
                "audience_relevance": "LOW",
                "search_intent": "LOW",
                "timeliness": "LOW",
                "practical_usefulness": "LOW",
                "visual_demonstration": "LOW",
                "shareability": "LOW",
                "evidence_strength": "MEDIUM",
                "production_feasibility": "HIGH",
                "follow_up_resource": "LOW",
            },
            rationale={"general": "Low audience interest"},
            resource_concept="None",
        )
        ranking = engine.rank_candidates([c1, c2])
        self.assertEqual(ranking["evaluated_count"], 2)
        self.assertEqual(ranking["recommended"]["topic_id"], "idea_1")
        self.assertGreater(c1["weighted_score"], c2["weighted_score"])

    def test_hook_optimizer_and_content_lock(self):
        optimizer = HookOptimizer()
        hook1 = HookCandidate(
            archetype="VISIBLE_RESULT_FIRST",
            spoken_hook_hinglish="Prompting ChatGPT is fine, but look at this running app.",
            on_screen_headline_english="BUILD AN APP|IN 60 SECONDS",
            first_frame_visual="Split terminal and UI",
            scores={
                "first_2s_clarity": "HIGH",
                "specificity": "HIGH",
                "credibility": "HIGH",
                "curiosity": "HIGH",
                "visual_demonstrability": "HIGH",
                "natural_hinglish": "HIGH",
                "content_alignment": "HIGH",
            },
            rationale="Demonstrates outcome immediately",
        )
        hook2 = HookCandidate(
            archetype="COMMON_EXPENSIVE_MISTAKE",
            spoken_hook_hinglish="Are you making this AI mistake?",
            on_screen_headline_english="STOP WASTING|API CREDITS",
            first_frame_visual="Red billing graph",
            scores={
                "first_2s_clarity": "MEDIUM",
                "specificity": "LOW",
                "credibility": "MEDIUM",
                "curiosity": "HIGH",
                "visual_demonstrability": "MEDIUM",
                "natural_hinglish": "HIGH",
                "content_alignment": "HIGH",
            },
            rationale="Generic warning",
        )
        ranked = optimizer.evaluate_candidates([hook1, hook2])
        self.assertEqual(ranked["recommended"]["candidate"]["archetype"], "VISIBLE_RESULT_FIRST")

        # Test locked script presentation optimization
        locked_opt = optimizer.optimize_locked_presentation(
            locked_narration_sample="तीन चाइनीज फ्री ओपन सोर्स टूल्स...",
            first_frame_artwork_concept="Three glowing terminal nodes",
            editorial_headline_lines=["3 AI TOOLS", "FOR DEVELOPERS"],
            timing_adjustments={"pause_shortening": "Safe boundary cuts"},
            caption_emphasis_words=["ChatDev", "CodeGeeX", "DeepSeek"],
            cover_headline="PICK THE|RIGHT AI TOOL",
        )
        self.assertEqual(locked_opt["spoken_audio_preservation"], "STRICTLY_UNTOUCHED")
        self.assertEqual(locked_opt["cover_concept"]["branding"], "Shyam Decode")
        self.assertEqual(locked_opt["cover_concept"]["handle"], "@shyam.decode")

    def test_diagnostics_and_experiment_log(self):
        diag = AnalyticsDiagnostics()
        hypotheses = diag.diagnose_video_performance({
            "views": 1000,
            "retention_3s": 52.0,  # Below 65%
            "shares": 5,           # Low share ratio
            "follows": 1,
            "comments": 30,
            "link_deliveries": 2,  # Low delivery ratio
        })
        areas = {h["area"] for h in hypotheses}
        self.assertIn("EARLY_RETENTION", areas)
        self.assertIn("SHAREABILITY", areas)
        self.assertIn("RESOURCE_DELIVERY", areas)

        log_file = Path(self.tmp.name) / "test_exp.json"
        mgr = ExperimentLogManager(log_path=log_file)
        exp = mgr.log_experiment(
            experiment_id="EXP-001",
            episode_id="ep004",
            hypothesis="Visual result first increases 3s retention by 15%",
            variant_a="Terminal output first frame",
            variant_b="Question title first frame",
            metric_tracked="retention_3s",
        )
        self.assertEqual(exp["experiment_id"], "EXP-001")
        self.assertTrue(log_file.exists())


if __name__ == "__main__":
    unittest.main()
