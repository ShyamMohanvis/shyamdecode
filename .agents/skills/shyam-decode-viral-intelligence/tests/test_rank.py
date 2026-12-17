import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from rank_reels import rank

def row(i,count=1000,**kw):
    r=dict(handle='example',reel_url=f'https://example.test/reel/{i}',published_at='2026-11-24T00:00:00+00:00',observed_at='2026-11-28T00:00:00+00:00',metric='views',count=str(count),source_url='https://example.test',eligible='yes',notes='synthetic test only')
    r.update(kw);return r
class Tests(unittest.TestCase):
    def test_outlier(self):
        x=rank([row(i) for i in range(8)]+[row(9,10000)])[0];self.assertEqual((x['ratio'],x['baseline_n'],x['status']),(10,8,'breakout'))
    def test_insufficient(self): self.assertEqual(rank([row(1)])[0]['status'],'insufficient_baseline')
    def test_age(self): self.assertEqual(rank([row(1,published_at='2026-11-27T00:00:00+00:00')])[0]['status'],'too_early')
    def test_stale(self): self.assertEqual(rank([row(1,published_at='2026-10-01T00:00:00+00:00')])[0]['status'],'stale')
    def test_metric_separation(self): self.assertEqual(rank([row(i,metric='plays') for i in range(8)]+[row(9,10000)])[0]['status'],'insufficient_baseline')
    def test_exclude(self): self.assertEqual(rank([row(1,eligible='no')])[0]['status'],'excluded')
    def test_duplicate(self): self.assertEqual(len(rank([row(1),row(1)])),1)
    def test_invalid(self):
        with self.assertRaises(ValueError): rank([row(1,-1)])
    def test_age_bucket(self):
        x=rank([row(i,published_at='2026-11-17T00:00:00+00:00') for i in range(8)]+[row(9,10000)])[0];self.assertEqual(x['status'],'insufficient_baseline')
    def test_latest(self): self.assertEqual(rank([row(1),row(1,2000,observed_at='2026-11-29T00:00:00+00:00')])[0]['count'],2000)
    def test_low_baseline(self): self.assertEqual(rank([row(i,20) for i in range(8)]+[row(9,200)])[0]['warning'],'low_baseline')
    def test_observation_window(self): self.assertEqual(rank([row(i,observed_at='2026-11-26T01:00:00+00:00') for i in range(8)]+[row(9,10000)])[0]['status'],'insufficient_baseline')
if __name__=='__main__': unittest.main()
