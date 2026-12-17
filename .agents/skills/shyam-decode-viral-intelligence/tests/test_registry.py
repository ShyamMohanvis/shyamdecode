import csv,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class RegistryTests(unittest.TestCase):
    def setUp(self):
        with (ROOT/'references/creators.csv').open(encoding='utf-8-sig',newline='') as f:self.rows=list(csv.DictReader(f))
    def test_25_unique(self):
        self.assertEqual(len(self.rows),25);self.assertEqual(len({r['handle'].lower() for r in self.rows}),25);self.assertEqual([int(r['rank']) for r in self.rows],list(range(1,26)))
    def test_international(self):
        self.assertEqual([r['handle'] for r in self.rows[20:]],['setupsai','sabrina_ramonov','karenxcheng','realrileybrown','softwarewithnick']);self.assertTrue(all(r['tier']=='P1' for r in self.rows[20:]))
    def test_source_ids(self):
        ids=set(re.findall(r'\*\*(S\d+)\*\*',(ROOT/'references/SOURCES.md').read_text()));self.assertEqual(len(ids),28)
        for r in self.rows:self.assertTrue(set(r['source_ids'].split(';'))<=ids)
    def test_urls(self):
        for r in self.rows:self.assertEqual(r['profile_url'],f"https://www.instagram.com/{r['handle']}/")
    def test_ranked_file(self):
        t=(ROOT/'references/RANKED_25.md').read_text();self.assertTrue(all('@'+r['handle'] in t for r in self.rows));self.assertIn('RANKED_25.md',(ROOT/'SKILL.md').read_text());self.assertFalse((ROOT/'references/RANKED_20.md').exists())
    def test_no_invented_medians(self):
        self.assertTrue(all(not r['median_views'] for r in self.rows[20:23]));self.assertEqual([r['median_views'] for r in self.rows[23:]],['61702','27248'])
