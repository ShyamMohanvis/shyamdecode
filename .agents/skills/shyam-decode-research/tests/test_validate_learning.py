import copy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_learning as learning


def receipt(idea=None):
    now = datetime.now(timezone.utc)
    brand = learning.BRAND
    return {
        "brand": brand, "account": learning.ACCOUNT, "experiment_id": brand + "|test",
        "idea_id": idea or brand + "|a",
        "analytics": {"workbook_id": learning.WORKBOOK, "source": learning.SOURCE, "health": "Healthy",
                      "fetched_at": now.isoformat(), "completed_at": (now - timedelta(hours=1)).isoformat()},
        "research_findings": ["Fixture: no verified new competitor observations."],
        "prior_observations": [observation("123456781", 60), observation("123456782", 70)],
        "experiment": {"variable": "hook", "primary_metric": "skip_rate_percent", "window_hours": 72,
                       "hypothesis": "Specific opening reduces skip rate.", "baseline": "Question first",
                       "variant": "Show problem in action", "controls": "Same format, duration and window"},
        "script_decisions": [{"evidence":"Synthetic fixture", "applied":"Action first", "limitation":"No causal claim"}],
        "published_result": None,
    }


def observation(key, skip, window=72):
    return {"account": learning.ACCOUNT, "media_id": key, "window_hours": window, "duration_seconds": 42,
            "cohort": "tutorial", "published_evidence": "verified publication link fixture",
            "metrics": dict.fromkeys(learning.FIELDS) | {"skip_rate_percent": skip, "shares": 0}}


class Learning(unittest.TestCase):
    def test_mixed_account_duplicate_and_stale_fail_closed(self):
        for change in ("foreign", "duplicate", "stale", "wrong_workbook", "partial"):
            original = receipt()
            if change == "foreign":
                original["prior_observations"][0]["account"] = "@someone.else"
            if change == "duplicate":
                original["prior_observations"].append(copy.deepcopy(original["prior_observations"][0]))
            if change == "stale":
                original["analytics"]["completed_at"] = "2025-01-01T00:00:00+00:00"
            if change == "wrong_workbook":
                original["analytics"]["workbook_id"] = "another-workbook"
            if change == "partial":
                original["analytics"]["health"] = "Partial"
            with self.subTest(change=change), self.assertRaises(ValueError):
                learning.validate(original)
        self.assertIsNone(learning.validate(receipt())["comparison"])

    def test_matched_results_keep_zero_and_ignore_mismatched_age(self):
        item = receipt()
        item["prior_observations"].append(observation("123456783", 100, 24))
        item["published_result"] = observation("123456784", 0)
        result = learning.validate(item)
        self.assertEqual(result["comparison"]["observed"], 0)
        self.assertEqual(result["comparison"]["difference"], -65)
        self.assertEqual(result["comparison"]["n"], 2)
        item["published_result"]["metrics"]["skip_rate_percent"] = None
        self.assertIsNone(learning.validate(item)["comparison"])

    def test_trial_requires_manual_evidence(self):
        item = receipt()
        item["prior_observations"][0]["trial_status"] = "verified_trial"
        with self.assertRaisesRegex(ValueError, "manual evidence"):
            learning.validate(item)

    def test_readonly_extraction_filters_before_persisting(self):
        oldest = int(datetime.now(timezone.utc).timestamp()) - 120
        class SheetsValues:
            def values(self):
                return self

            def batchGet(self, **params):
                self.params = params
                return self

            def execute(self):
                self.assertions = self.params["ranges"]
                return {"spreadsheetId": learning.WORKBOOK, "valueRanges": [{"values": [
                    ["account","dimension","media_product_type","ingested_at","insight_status","reach","views",
                     "ig_reels_avg_watch_time","reels_skip_rate","saved","shares","follows","caption_preview"],
                    ["@wrong","123456781","REELS", oldest,"collected",10,12,5000,40,1,1,4,"private"],
                    [learning.ACCOUNT,"123456789","REELS", oldest,"collected",10,12,5000,40,1,0,"","own caption"],
                    [learning.ACCOUNT,"123456789","REELS", oldest-60,"collected",9,11,4000,45,1,1,2],
                ]},{"values":[
                    ["source","account","last_complete_at","health","instagram_export_truncated"],
                    [learning.SOURCE,learning.ACCOUNT,oldest,"Healthy","false"],
                ]}]}
        api = SheetsValues()
        collected = learning.fetch_account_analytics(api)["prior_observations"]
        self.assertEqual(api.assertions, ["'Instagram_Performance'!A3:V", "'System_Health'!A3:M"])
        self.assertEqual(len(collected), 1)
        self.assertEqual(collected[0]["metrics"]["shares"], 0)
        self.assertIsNone(collected[0]["metrics"]["attributed_follows"])
        self.assertEqual(collected[0]["metrics"]["average_watch_seconds"], 5)
        self.assertNotIn("caption", str(collected))

    def test_unmatched_inputs_create_no_result(self):
        item = receipt()
        for row in item["prior_observations"]:
            row["window_hours"] = None
        item["published_result"] = observation("123456785", 22)
        self.assertIsNone(learning.validate(item)["comparison"])
