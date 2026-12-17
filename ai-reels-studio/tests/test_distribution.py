import json
import unittest
from pathlib import Path
from unittest.mock import Mock

from src.distribution.__main__ import asset, dry_run, inspect_read_only
from src.distribution.analytics import weekly
from src.distribution.qa import blockers, https, source_url
from src.distribution.seo import build

ROOT=Path(__file__).resolve().parents[1]/"episodes/ep004-open-ai-tools"


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.brief=json.loads((ROOT/"publication.json").read_text(encoding="utf8"))
        self.packages=build(self.brief,self.brief["official_resources"])

    def test_complete_copy_and_limits(self):
        self.assertEqual(set(self.packages),{"instagram","youtube","facebook"})
        self.assertEqual(len(self.packages["youtube"]["titles"]),5)
        self.assertEqual(len(self.packages["instagram"]["titles"]),3)
        self.assertNotEqual(self.packages["instagram"]["caption"],self.packages["facebook"]["post_text"])
        self.assertTrue(all(len(t)<=100 for t in self.packages["youtube"]["titles"]))

    def test_invalid_claims_duplicate_titles_and_wrong_resource(self):
        self.brief["resource"].update(episode="wrong",keyword="WRONG",public_url="http://localhost")
        self.packages["youtube"]["titles"][1]=self.packages["youtube"]["titles"][0]
        self.packages["instagram"]["caption"]="Guaranteed viral results"
        results=" ".join(blockers(self.brief,self.packages))
        for expected in ("mismatch","duplicate","unsupported","absent","requires confirmed"):
            self.assertIn(expected,results)
        self.assertFalse(https("https://u:secret@example.com"))
        self.assertFalse(https("https://example.com/?token=private"))

    def test_marketplace_identity_in_source_citations(self):
        listing = "https://marketplace.visualstudio.com/items?itemName=aminer.codegeex"
        self.assertTrue(source_url(listing))
        self.assertFalse(https(listing))
        self.assertFalse(source_url(listing + "&token=secret"))
        self.assertFalse(source_url(listing.replace("visualstudio.com", "example.com")))

    def test_offline_state_and_idempotency(self):
        a=dry_run(self.brief,"instagram",{}, "fingerprint",["verification pending"])
        b=dry_run(self.brief,"instagram",{"caption":"revision"}, "fingerprint",[])
        self.assertFalse(a["upload_called"])
        self.assertIsNone(a["post_id"])
        self.assertIn("publication approval missing",a["blockers"])
        self.assertEqual(a["idempotency_key"],b["idempotency_key"])

    def test_rate_limit_and_api_failure(self):
        m=Mock()
        m.preflight.side_effect=[(429,120),(429,1),(503,0)]
        delay=Mock()
        self.assertEqual(inspect_read_only(m,delay),{"status":503,"eligible":False,"upload_called":False})
        self.assertEqual([c.args[0] for c in delay.call_args_list],[60,1])
        m.upload.assert_not_called()

    def test_missing_asset_and_missing_metrics(self):
        with self.assertRaisesRegex(ValueError,"Missing"):
            asset(ROOT.resolve(),"missing.png")
        rows=[dict(platform="youtube",posted_at="2026-11-19T00:00:00+00:00",
                   observed_at="2026-11-20T00:00:00+00:00",views=0)]
        m=weekly(rows)[0]["metrics"]
        self.assertEqual(m["views"],{"median":0,"available":1})
        self.assertEqual(m["retention"],{"median":None,"available":0})
