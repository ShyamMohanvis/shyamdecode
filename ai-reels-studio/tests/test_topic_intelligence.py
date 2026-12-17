import json
import unittest
from pathlib import Path

from src.distribution.topic_intelligence import (
    analyze_topic_opportunity,
    SOURCE_GOOGLE_SEARCH,
    SOURCE_INSTAGRAM_REFERENCE,
    SOURCE_INTERNAL_PLATFORM_ANALYTICS,
    SOURCE_OFFICIAL_PRODUCT_SOURCE,
    SOURCE_OPENSEO_DATAFORSEO,
    SOURCE_YOUTUBE_REFERENCE,
)

ROOT = Path(__file__).resolve().parents[1]


class TopicIntelligenceTests(unittest.TestCase):
    def setUp(self):
        pub_path = ROOT / "episodes/ep004-open-ai-tools/publication.json"
        self.pub = json.loads(pub_path.read_text(encoding="utf-8-sig"))
        self.result = analyze_topic_opportunity(
            episode_id=self.pub["episode"],
            topic=self.pub["topic"],
            audience=self.pub["audience"],
            tools=self.pub["tools"],
            primary_keywords=self.pub["keywords"],
            related_candidates=self.pub.get("alternate_terms", []),
            official_resources=self.pub["official_resources"],
            max_budget=0.0,
        )

    def test_provenance_matrix_contains_all_discrete_sources(self):
        matrix = self.result["provenance_matrix"]
        required = {
            SOURCE_GOOGLE_SEARCH,
            SOURCE_OPENSEO_DATAFORSEO,
            SOURCE_INSTAGRAM_REFERENCE,
            SOURCE_YOUTUBE_REFERENCE,
            SOURCE_OFFICIAL_PRODUCT_SOURCE,
            SOURCE_INTERNAL_PLATFORM_ANALYTICS,
        }
        self.assertTrue(required.issubset(set(matrix.keys())))
        self.assertEqual(matrix[SOURCE_OPENSEO_DATAFORSEO]["status"], "BLOCKED_BUDGET_CEILING")
        self.assertEqual(matrix[SOURCE_OPENSEO_DATAFORSEO]["api_cost_incurred"], 0.0)

    def test_platform_metadata_limits(self):
        yt = self.result["youtube"]
        self.assertEqual(len(yt["titles"]), 5)
        for t in yt["titles"]:
            self.assertLessEqual(len(t), 100)

        ig = self.result["instagram"]
        self.assertEqual(len(ig["titles"]), 3)
        self.assertLessEqual(len(ig["hashtags"]), 5)
        self.assertLessEqual(len(ig["long_caption"]), 2200)

    def test_brand_naming_is_strictly_shyam_decode(self):
        ig = self.result["instagram"]
        yt = self.result["youtube"]
        fb = self.result["facebook"]

        blob = json.dumps([ig, yt, fb]).lower()
        self.assertNotIn("shyam.decoded", blob)
        self.assertNotIn("@shyamdecoded", blob)
        self.assertEqual(ig["account"], "@shyam.decode")
        self.assertEqual(ig["brand"], "Shyam Decode")
        self.assertEqual(fb["page_identity"], "Shyam Decode")


if __name__ == "__main__":
    unittest.main()
