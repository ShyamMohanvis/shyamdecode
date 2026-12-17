import unittest, sys, copy
from datetime import datetime,timezone,timedelta
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from sd_sync import validate,validate_analytics,CONFIG,column
NOW=datetime(2026,11,30,12,tzinfo=timezone.utc)
def sample():
    tabs={k:[v[:]] for k,v in CONFIG['headers'].items()}
    tabs['Master Dashboard'].append(['Brand ID','SD'])
    for region,handles in CONFIG['competitors'].items():
        tabs['Competitor Tracker'].extend([[h,region,'','','Fixed'] for h in handles])
    return {'spreadsheet_id':CONFIG['spreadsheet_id'],'fetched_at':NOW.isoformat(),'tabs':tabs}
class Test(unittest.TestCase):
    def test_cold_start(self):
        r=validate(sample(),NOW);self.assertEqual(r['ready_ids'],[]);self.assertEqual(r['owned_analytics_rows'],0)
    def test_wrong_id(self):
        d=sample();d['spreadsheet_id']='wrong';self.assertRaises(ValueError,validate,d,NOW)
    def test_wrong_brand(self):
        d=sample();d['tabs']['Master Dashboard'][1][1]='OTHER';self.assertRaises(ValueError,validate,d,NOW)
    def test_schema(self):
        d=sample();d['tabs']['Trending AI Tools'][0]=['bad'];self.assertRaises(ValueError,validate,d,NOW)
    def test_roster(self):
        d=sample();d['tabs']['Competitor Tracker'].pop();self.assertRaises(ValueError,validate,d,NOW)
    def test_duplicate(self):
        d=sample();d['tabs']['Trial Reel Ideas'] += [['SD|x'],['SD|x']];self.assertRaises(ValueError,validate,d,NOW)
    def test_foreign_key(self):
        d=sample();d['tabs']['Learning Memory'].append(['OTHER|x']);self.assertRaises(ValueError,validate,d,NOW)
    def test_ready_with_verified_report(self):
        d=sample();d['tabs']['Daily Research'].append(['SD|run','2026-11-30',25,25,0,0,'','','','SAVED']);d['tabs']['Trial Reel Ideas'].append(['SD|x']+['']*8+['Ready']);self.assertEqual(validate(d,NOW)['ready_ids'],['SD|x'])
        d['fetched_at']=(NOW-timedelta(hours=40)).isoformat();self.assertEqual(validate(d,NOW)['ready_ids'],[])
    def test_not_saved(self):
        d=sample();d['tabs']['Daily Research'].append(['SD|run','2026-11-30',25,25,0,0,'','','','NOT SAVED']);d['tabs']['Trial Reel Ideas'].append(['SD|x']+['']*8+['Ready']);self.assertEqual(validate(d,NOW)['ready_ids'],[])
    def test_columns(self):self.assertEqual((column(19),column(27)),('S','AA'))

class AnalyticsTest(unittest.TestCase):
    def sample_analytics(self):
        tabs={k:[v[:]] for k,v in CONFIG['analytics_headers'].items()}
        tabs['Instagram_Performance'].append(['2026-11-30','@shyam.decode','VIDEO','media1',None,None,2,3,None,None])
        tabs['System_Health'].append(['meta_insights',NOW.timestamp(),'ok'])
        return {'spreadsheet_id':CONFIG['analytics_id'],'fetched_at':NOW.isoformat(),'tabs':tabs}
    def test_valid_analytics(self):
        r=validate_analytics(self.sample_analytics(),NOW);self.assertEqual(r['status'],'available');self.assertEqual(r['media_rows'],1)
    def test_cross_brand_row(self):
        a=self.sample_analytics();a['tabs']['Instagram_Performance'][1][1]='@other';self.assertRaises(ValueError,validate_analytics,a,NOW)
    def test_wrong_analytics_id(self):
        a=self.sample_analytics();a['spreadsheet_id']='wrong';self.assertRaises(ValueError,validate_analytics,a,NOW)
    def test_unapproved_tab(self):
        a=self.sample_analytics();a['tabs']['Orders_Redacted']=[['x']];self.assertRaises(ValueError,validate_analytics,a,NOW)
    def test_caption_rejection(self):
        a=self.sample_analytics();a['tabs']['Instagram_Performance'][1].append('caption');self.assertRaises(ValueError,validate_analytics,a,NOW)
    def test_source_stale_despite_fresh_snapshot(self):
        a=self.sample_analytics();a['tabs']['System_Health'][1][1]=(NOW-timedelta(hours=72)).timestamp();self.assertEqual(validate_analytics(a,NOW)['status'],'stale_or_unverified')
    def test_snapshot_stale(self):
        a=self.sample_analytics();a['fetched_at']=(NOW-timedelta(hours=40)).isoformat();self.assertEqual(validate_analytics(a,NOW)['status'],'stale_or_unverified')
    def test_brand_defaults(self):
        self.assertEqual(CONFIG['duration_seconds'],[35,45]);self.assertEqual(CONFIG['cta'],'Topic-specific approved keyword')
