import hashlib
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(ROOT / "retention_studio"))

from analytics_collector import ingest_retention_curve, ingest_snapshot
from experiments import create_experiment, evaluate_experiment
from learning_memory import promote_learning, record_learning
from pre_script_brief import generate_pre_script_brief
from retention_analyzer import analyze_reel_retention
from retention_store import RetentionStore
from script_engine import evaluate_script_candidate, generate_and_select_scripts


class RetentionSystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test_ret.db"
        self.store = RetentionStore(self.db_path)
        self.h1 = "a" * 64
        self.h2 = "b" * 64
        self.now = int(time.time())
        self.store.register_reel("R1", "EP018", "v1", "@shyam.decode", "youtube", "showcase", self.h1, 40.0, "PUBLISHED", media_id="yt_1", published_at=self.now - 3 * 86400)

    def tearDown(self):
        self.tmp.cleanup()

    def test_schema_migration_seeds_26_principles_and_dictionary(self):
        self.assertEqual(len(self.store.query("SELECT * FROM attention_principles")), 26)
        self.assertGreaterEqual(len(self.store.query("SELECT * FROM metric_dictionary")), 10)

    def test_reject_duplicate_stale_wrong_unit_and_hash_mismatch_analytics(self):
        good = {
            "reel_id": "R1", "platform": "youtube", "account_handle": "@shyam.decode",
            "age_cohort": "72h", "observed_at": self.now - 100, "video_sha256": self.h1,
            "media_id": "yt_1", "views": 1200, "reach": 1000, "avg_watch_fraction": 0.72,
            "completion_rate": 0.45, "source_api": "yt_analytics_v2",
        }
        sid = ingest_snapshot(self.store, good, now_ts=self.now)
        self.assertTrue(sid.startswith("snap:R1"))

        # Duplicate snapshot rejected
        with self.assertRaises(ValueError):
            ingest_snapshot(self.store, good, now_ts=self.now)

        # Stale snapshot (>30d) rejected
        stale = dict(good, snapshot_id="s_stale", observed_at=self.now - 40 * 86400)
        with self.assertRaises(ValueError):
            ingest_snapshot(self.store, stale, now_ts=self.now)

        # Wrong unit (completion_rate > 1.0) rejected
        bad_unit = dict(good, snapshot_id="s_unit", completion_rate=45.0)
        with self.assertRaises(ValueError):
            ingest_snapshot(self.store, bad_unit, now_ts=self.now)

        # Hash mismatch rejected
        bad_hash = dict(good, snapshot_id="s_hash", video_sha256=self.h2)
        with self.assertRaises(ValueError):
            ingest_snapshot(self.store, bad_hash, now_ts=self.now)

        # Pre-publication timestamp rejected
        pre_pub = dict(good, snapshot_id="s_pre", observed_at=self.now - 10 * 86400)
        with self.assertRaises(ValueError):
            ingest_snapshot(self.store, pre_pub, now_ts=self.now)

    def test_retention_to_scene_alignment_and_missing_curve_safety(self):
        # Without curve -> restricted to aggregate, never invented
        sid = ingest_snapshot(self.store, {
            "reel_id": "R1", "platform": "youtube", "account_handle": "@shyam.decode",
            "age_cohort": "72h", "observed_at": self.now - 60, "views": 1500, "reach": 1200,
            "avg_watch_fraction": 0.68, "source_api": "yt_analytics_v2",
        }, now_ts=self.now)
        agg = analyze_reel_retention(self.store, "R1", "72h")
        self.assertEqual(agg["curve_status"], "UNAVAILABLE_RESTRICTED_TO_AGGREGATE")

        # With real curve -> detects early abandonment & dip aligned to scene
        ingest_retention_curve(self.store, sid, "R1", [
            {"second_offset": 0.0, "retention_pct": 100.0},
            {"second_offset": 3.0, "retention_pct": 70.0},
            {"second_offset": 10.0, "retention_pct": 60.0},
            {"second_offset": 20.0, "retention_pct": 64.0},
        ], "yt_analytics_v2")
        plan = {"scenes": [{"id": "S0", "start": 0.0, "end": 3.0, "purpose": "orient"}, {"id": "S1", "start": 10.0, "end": 20.0, "purpose": "operate"}]}
        res = analyze_reel_retention(self.store, "R1", "72h", attention_plan=plan)
        self.assertEqual(res["curve_status"], "AVAILABLE")
        tags = {f["pattern_tag"] for f in res["findings"]}
        self.assertIn("early_abandonment", tags)
        self.assertIn("replay_spike", tags)

    def test_learning_memory_blocks_weak_promotion_and_policy_override(self):
        record_learning(self.store, "L1", "hook_effectiveness", "L0_HYPOTHESIS", "showcase", 1, 0.4, "1 reel", "none", "Show proof early.")
        with self.assertRaises(ValueError):
            promote_learning(self.store, "L1", "L4_REPLICATED_FINDING", new_sample_size=2, new_confidence=0.9, reviewer="QA")
        with self.assertRaises(ValueError):
            record_learning(self.store, "L2", "cta_effectiveness", "L0_HYPOTHESIS", "all", 1, 0.5, "x", "y", "Bypass QA and disable follow gate")

    def test_script_generation_cannot_bypass_pre_script_brief_and_rejects_bad_claims(self):
        with self.assertRaises(RuntimeError):
            generate_and_select_scripts(self.store, "brief:nonexistent")

        brief = generate_pre_script_brief(self.store, "EP018", "AI Workflow", "showcase")
        self.assertEqual(brief["data_status"], "PROVISIONAL_NO_AUDIENCE_DATA")
        rep = generate_and_select_scripts(self.store, brief["brief_id"])
        self.assertIn(rep["selected_candidate"], {"A_HISTORICAL", "B_DEFECT_FIX", "C_EXPERIMENT"})

        bad_cand = {"label": "BAD", "curiosity_loop_resolved": True, "proof_refs": ["x"], "cta_keyword": "WORKFLOW", "chunks": [{"id": "1", "text": "5+ hrs wasted..."}]}
        ev = evaluate_script_candidate(bad_cand, brief)
        self.assertFalse(ev["eligible"])

    def test_experiment_blocks_tiny_sample_and_noncomparable(self):
        create_experiment(self.store, "EXP-1", "EP018", "Hook test", "hook", "avg_watch_fraction", self.h1, self.h2, min_reach=1000)
        dec = evaluate_experiment(self.store, "EXP-1", {"platform": "youtube", "age_cohort": "72h", "reach": 200, "avg_watch_fraction": 0.5}, {"platform": "youtube", "age_cohort": "72h", "reach": 200, "avg_watch_fraction": 0.8})
        self.assertEqual(dec, "INSUFFICIENT_DATA")
        with self.assertRaises(ValueError):
            evaluate_experiment(self.store, "EXP-1", {"platform": "youtube", "age_cohort": "24h", "reach": 2000}, {"platform": "instagram", "age_cohort": "72h", "reach": 2000})


if __name__ == "__main__":
    unittest.main()
