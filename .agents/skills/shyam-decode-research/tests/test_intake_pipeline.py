import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import sd_job  # noqa: E402
import sd_sheets_access  # noqa: E402
import sd_sync  # noqa: E402
from test_sync import sample  # noqa: E402

NOW = datetime(2026, 12, 8, 9, 0, tzinfo=timezone.utc)


def fresh_doc(now=NOW, ready=False):
    doc = sample()
    doc["fetched_at"] = now.isoformat()
    doc["tabs"]["Daily Research"].append(
        ["SD|2026-12-07|evening", "2026-12-07", 25, 25, 0, 0, "summary", "https://chatgpt.com/c/abc", "none", "Saved"]
    )
    status = "Ready" if ready else "Research"
    doc["tabs"]["Trial Reel Ideas"].append(
        ["SD|2026-12-08|notebooklm-podcast", "2026-12-08", "NotebookLM", "", "", None, "", "", "", status, "OK"]
    )
    doc["learning_analytics"] = {
        "analytics": {
            "workbook_id": sd_sync.CONFIG["analytics_id"],
            "source": "meta_insights",
            "health": "Healthy",
            "fetched_at": now.isoformat(),
            "completed_at": (now - timedelta(hours=12)).isoformat(),
        },
        "prior_observations": [],
    }
    return doc


class IntakePipelineTests(unittest.TestCase):
    def test_stale_data_blocks_ready_and_refresh_preserves_prior_cache(self):
        doc = fresh_doc(NOW, ready=True)
        doc["fetched_at"] = (NOW - timedelta(hours=40)).isoformat()
        res = sd_sync.validate(doc, NOW)
        self.assertFalse(res["snapshot_fresh"])
        self.assertEqual(res["ready_ids"], [])

        doc_old_report = fresh_doc(NOW, ready=True)
        doc_old_report["tabs"]["Daily Research"][1][1] = "2026-12-01"
        res_rep = sd_sync.validate(doc_old_report, NOW)
        self.assertFalse(res_rep["report_fresh"])
        self.assertEqual(res_rep["ready_ids"], [])

        doc_old_source = fresh_doc(NOW, ready=True)
        doc_old_source["learning_analytics"]["analytics"]["completed_at"] = (NOW - timedelta(hours=72)).isoformat()
        res_src = sd_sync.validate(doc_old_source, NOW)
        self.assertFalse(res_src["analytics"]["source_fresh"])

        with tempfile.TemporaryDirectory() as td:
            cache = Path(td) / "sd_snapshot.json"
            cache.write_text('{"preserved": true}', encoding="utf-8")
            with mock.patch.object(sd_sync, "LOCAL_CACHE", cache), \
                 mock.patch.object(sd_sync, "fetch", return_value=doc_old_source), \
                 mock.patch.object(sys, "argv", ["sd_sync.py", "--existing-oauth", "--refresh-local"]):
                rc = sd_sync.main()
            self.assertEqual(rc, 1)
            self.assertEqual(json.loads(cache.read_text(encoding="utf-8")), {"preserved": True})

    def test_missing_credentials_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "missing-reader.dpapi"
            with self.assertRaisesRegex(ValueError, "No enrolled Shyam Decode"):
                sd_sheets_access.refresh(missing)
            with mock.patch.object(sd_sheets_access, "READER", missing), \
                 mock.patch.object(sys, "argv", ["sd_sync.py", "--existing-oauth"]):
                rc = sd_sync.main()
            self.assertEqual(rc, 1)

    def test_missing_approvals_block_claim_and_pre_production_gate(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / ".agents/skills/shyam-decode-research"
            p.mkdir(parents=True)
            shutil.copy(Path(__file__).resolve().parents[1] / "brand.json", p / "brand.json")
            ledger = sd_job.Ledger(root)
            try:
                snap_research = root / "snap_research.json"
                snap_research.write_text(json.dumps(fresh_doc(datetime.now(timezone.utc), ready=False)), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "not Ready"):
                    ledger.apply("claim", "SD|2026-12-08|notebooklm-podcast", "antigravity", snap_research, "chat approval")

                snap_ready = root / "snap_ready.json"
                snap_ready.write_text(json.dumps(fresh_doc(datetime.now(timezone.utc), ready=True)), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Explicit job approval"):
                    ledger.apply("claim", "SD|2026-12-08|notebooklm-podcast", "antigravity", snap_ready, "   ")

                with mock.patch.object(sys, "argv", ["sd_sync.py", "--input", str(snap_research), "--require-ready"]):
                    self.assertEqual(sd_sync.main(), 1)
            finally:
                ledger.db.close()

    def test_invalid_schema_fails_closed(self):
        doc_tz = fresh_doc(NOW)
        doc_tz["fetched_at"] = "2026-12-08T09:00:00"
        with self.assertRaisesRegex(ValueError, "timezone"):
            sd_sync.validate(doc_tz, NOW)

        doc_hdr = fresh_doc(NOW)
        doc_hdr["tabs"]["Trial Reel Ideas"][0] = ["Wrong"]
        with self.assertRaisesRegex(ValueError, "Wrong/missing header"):
            sd_sync.validate(doc_hdr, NOW)

        doc_health = fresh_doc(NOW)
        doc_health["learning_analytics"]["analytics"]["health"] = "Degraded"
        with self.assertRaisesRegex(ValueError, "Wrong or incomplete SD analytics source"):
            sd_sync.validate(doc_health, NOW)

    def test_cross_brand_contamination_rejected(self):
        doc_pk = fresh_doc(NOW)
        doc_pk["tabs"]["Trial Reel Ideas"].append(["PK|2026-12-08|leak"])
        with self.assertRaisesRegex(ValueError, "Foreign key"):
            sd_sync.validate(doc_pk, NOW)

        doc_brand = fresh_doc(NOW)
        doc_brand["tabs"]["Master Dashboard"][1][1] = "PK"
        with self.assertRaisesRegex(ValueError, "Brand ID mismatch"):
            sd_sync.validate(doc_brand, NOW)

        analytics = {
            "spreadsheet_id": sd_sync.CONFIG["analytics_id"],
            "fetched_at": NOW.isoformat(),
            "tabs": {
                "Instagram_Performance": [
                    sd_sync.CONFIG["analytics_headers"]["Instagram_Performance"],
                    ["2026-12-08", "@pramaankatha", "VIDEO", "12345678", None, None, 1, 0, None, None],
                ],
                "System_Health": [
                    sd_sync.CONFIG["analytics_headers"]["System_Health"],
                    ["meta_insights", NOW.timestamp(), "ok"],
                ],
            },
        }
        with self.assertRaisesRegex(ValueError, "Non-SD analytics row"):
            sd_sync.validate_analytics(analytics, NOW)

    def test_atomic_write_and_duplicate_prevention(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "sd_snapshot.json"
            out.write_text('{"good": 1}', encoding="utf-8")
            with self.assertRaises(TypeError):
                sd_sync.save_snapshot({"bad": object()}, out)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), {"good": 1})

            sd_sync.save_snapshot({"good": 2}, out)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), {"good": 2})

        doc_dup = fresh_doc(NOW)
        doc_dup["tabs"]["Trial Reel Ideas"].append(doc_dup["tabs"]["Trial Reel Ideas"][1][:])
        with self.assertRaisesRegex(ValueError, "Duplicate key"):
            sd_sync.validate(doc_dup, NOW)


if __name__ == "__main__":
    unittest.main()
