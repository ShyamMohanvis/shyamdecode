import tempfile
import unittest
from pathlib import Path

from src.distribution.openseo_adapter import (
    OpenSEOResearchAdapter,
    SOURCE_GOOGLE_SEARCH,
    SOURCE_OPENSEO_DATAFORSEO,
    _intent_from_query,
)


class OpenSEOAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.adapter = OpenSEOResearchAdapter(cache_dir=Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_zero_budget_blocks_paid_calls_and_preserves_none_metrics(self):
        res = self.adapter.query(
            topic="AI Developer Tools",
            audience="Software Engineers",
            country="IN",
            language="en",
            primary_keywords=["ChatDev", "CodeGeeX", "DeepSeek V3"],
            related_candidates=["multi-agent workflow", "VS Code extension"],
            research_type="KEYWORD_EXPANSION",
            max_budget=0.00,
        )
        self.assertEqual(res["provider"], SOURCE_GOOGLE_SEARCH)
        self.assertEqual(res["api_cost"], 0.00)
        self.assertIsNone(res["search_volume"])
        self.assertIsNone(res["keyword_difficulty"])
        self.assertEqual(len(res["keyword_variants"]), 6)
        self.assertTrue(all(v["search_volume"] is None for v in res["keyword_variants"]))
        self.assertTrue(any("Paid DataForSEO API call blocked" in lim for lim in res["limitations"]))

    def test_intent_classification_heuristics(self):
        self.assertEqual(_intent_from_query("DeepSeek API pricing"), "commercial")
        self.assertEqual(_intent_from_query("How to use ChatDev"), "informational")
        self.assertEqual(_intent_from_query("CodeGeeX VS Code extension marketplace"), "navigational")
        self.assertEqual(_intent_from_query("ChatDev setup and install guide"), "technical_setup")

    def test_cache_hit_on_identical_query(self):
        params = {
            "topic": "DeepSeek V3 Local Requirements",
            "audience": "Developers",
            "country": "IN",
            "language": "en",
            "max_budget": 0.0,
        }
        res1 = self.adapter.query(**params)
        self.assertFalse(res1.get("cached", False))

        res2 = self.adapter.query(**params)
        self.assertTrue(res2.get("cached", False))
        self.assertEqual(res1["query"], res2["query"])

    def test_unsupported_research_type_raises(self):
        with self.assertRaises(ValueError):
            self.adapter.query(
                topic="Test",
                audience="Devs",
                research_type="INVALID_TYPE",
            )


if __name__ == "__main__":
    unittest.main()
