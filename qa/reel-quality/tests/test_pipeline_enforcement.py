import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEMPLATES = ROOT / "brand" / "shyam_decode_editorial_v2" / "templates"
AUTOMATIONS = ROOT / "automations"
QA_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(QA_DIR))
sys.path.insert(0, str(TEMPLATES))
sys.path.insert(0, str(AUTOMATIONS))

import qa
import shyam_decode_v2_core as core
import database
import meta_comment_dm_automation as auto
from meta_client import FollowerStatus


class MockMeta:
    def __init__(self, status_map):
        self.status_map = status_map
        self.sent_dms = []
        self.private_replies = []

    def send_private_reply(self, cid, msg):
        self.private_replies.append((cid, msg))
        return {"success": True, "message_id": "pr_" + cid}

    def post_comment_reply(self, cid, msg):
        return {"success": True}

    def get_user_profile(self, igsid):
        return {"status": self.status_map.get(igsid, FollowerStatus.UNKNOWN), "username": "u_" + igsid}

    def send_direct_message(self, igsid, msg):
        self.sent_dms.append((igsid, msg))
        return {"success": True, "message_id": f"dm_{len(self.sent_dms)}"}


class PipelineEnforcementTests(unittest.TestCase):
    def test_narration_rejects_truncated_ending(self):
        with self.assertRaises(ValueError):
            core.validate_narration_chunks([{"text": "Aur time bachana hai toh..."}])
        with self.assertRaises(ValueError):
            core.validate_narration_chunks([{"text": "Aur time bachana hai toh"}])
        core.validate_narration_chunks([{"text": "Abhi comment karo WORKFLOW!"}])

    def test_srt_validator_rejects_fast_cps_and_exports_valid(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "c.srt"
            with self.assertRaises(ValueError):
                core.validate_and_export_srt([(0.0, 1.0, [("This text is way too fast for 1 second!", False)])], 5.0, out)
            core.validate_and_export_srt([(0.0, 2.0, [("Short valid cue", True)])], 5.0, out)
            self.assertTrue(out.is_file())

    def test_publish_gate_blocks_missing_modified_stale_and_draft(self):
        ep_dir = ROOT / "episodes" / "ep018-ai-workflow-system"
        vid = ep_dir / "outputs" / "ep018_v2_candidate.mp4"
        srt = ep_dir / "outputs" / "ep018_v2_candidate.srt"
        rev = ep_dir / "qa_runs" / "candidate_c2_review.json"
        rep = ep_dir / "qa_runs" / "candidate_c2_reviewed.json"
        if not (vid.is_file() and rep.is_file()):
            self.skipTest("EP018 C2 artifacts not present")

        # 1. Draft/BLOCKED report must be blocked from publishing
        with self.assertRaises(ValueError):
            core.enforce_publish_gate(vid, rep, srt, rev)

        # 2. Missing review file must be blocked
        with self.assertRaises(FileNotFoundError):
            core.enforce_publish_gate(vid, rep, srt, Path(vid.parent / "missing_review.json"))

        # 3. Modified video hash must be blocked
        with tempfile.TemporaryDirectory() as t:
            fake_vid = Path(t) / "modified.mp4"
            fake_vid.write_bytes(vid.read_bytes() + b"\x00")
            with self.assertRaises(ValueError):
                core.enforce_publish_gate(fake_vid, rep, srt, rev)

            # 4. Stale engine hash in report must be blocked
            stale_rep = Path(t) / "stale.json"
            data = json.loads(rep.read_text(encoding="utf-8"))
            data["engine_sha256"] = "0" * 64
            stale_rep.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                core.enforce_publish_gate(vid, stale_rep, srt, rev)

    def test_workflow_cta_follower_nonfollower_duplicate_and_unknown(self):
        with tempfile.TemporaryDirectory() as t:
            db = database.AutomationDatabase(str(Path(t) / "cta.db"))
            try:
                meta = MockMeta({"u_f": FollowerStatus.FOLLOWER, "u_nf": FollowerStatus.NON_FOLLOWER, "u_u": FollowerStatus.UNKNOWN})
                cfg = {"DB": db, "META_CLIENT": meta, "RESOURCE_PDF_URL": "", "ENABLE_PUBLIC_REPLIES": False}

                auto.handle_comment_event({"id": "c1", "text": "WORKFLOW", "from": {"username": "a"}, "media": {"id": "m1"}}, cfg)
                auto.handle_comment_event({"id": "c1", "text": "WORKFLOW", "from": {"username": "a"}, "media": {"id": "m1"}}, cfg)
                self.assertEqual(len(meta.private_replies), 1)
                self.assertNotIn("https://", meta.private_replies[0][1])

                auto.handle_messaging_event({"sender": {"id": "u_f"}, "message": {"mid": "m1", "text": "WORKFLOW"}}, cfg)
                self.assertIn("EP018", meta.sent_dms[-1][1])
                self.assertNotIn("Episode 007", meta.sent_dms[-1][1])

                auto.handle_messaging_event({"sender": {"id": "u_nf"}, "message": {"mid": "m2", "text": "WORKFLOW"}}, cfg)
                self.assertIn("Follow @shyam.decode", meta.sent_dms[-1][1])
                self.assertNotIn("https://", meta.sent_dms[-1][1])

                meta.status_map["u_nf"] = FollowerStatus.FOLLOWER
                auto.handle_messaging_event({"sender": {"id": "u_nf"}, "message": {"mid": "m3", "text": "CHECK"}}, cfg)
                self.assertIn("EP018", meta.sent_dms[-1][1])

                auto.handle_messaging_event({"sender": {"id": "u_u"}, "message": {"mid": "m4", "text": "WORKFLOW"}}, cfg)
                self.assertNotIn("https://", meta.sent_dms[-1][1])
            finally:
                if getattr(database._local, "connection", None) is not None:
                    database._local.connection.close()
                    database._local.connection = None

    def test_attention_plan_validation_and_reconciliation(self):
        tpl = ROOT / ".agents" / "skills" / "shyam-attention-retention" / "fixtures" / "plan_template.json"
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "plan.json"
            p.write_text(tpl.read_text(encoding="utf-8"), encoding="utf-8")
            with self.assertRaises(ValueError):
                core.validate_attention_plan(p, require_pass=True)
            with self.assertRaises(ValueError):
                core.reconcile_attention_plan(p, actual_duration=25.0)


if __name__ == "__main__":
    unittest.main()
