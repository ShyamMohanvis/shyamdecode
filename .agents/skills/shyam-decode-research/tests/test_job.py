import tempfile, unittest, json, sys, shutil
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from sd_job import Ledger, STAGES
from test_sync import sample
from test_validate_learning import receipt
class Job(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); p=self.root/'.agents/skills/shyam-decode-research';p.mkdir(parents=True);shutil.copy(Path(__file__).resolve().parents[1]/'brand.json',p/'brand.json');self.ledger=Ledger(self.root)
        d=sample();n=datetime.now(timezone.utc);d['fetched_at']=n.isoformat();d['tabs']['Daily Research'].append(['SD|run',n.date().isoformat(),25,25,0,0,'','','','SAVED']);d['tabs']['Trial Reel Ideas'] += [[f'SD|{x}']+['']*8+['Ready'] for x in ('a','b')];self.snap=self.root/'snapshot.json';self.snap.write_text(json.dumps(d));self.art=self.root/'learning.md';self.art.write_text('fixture')
        (self.root/'EXPERIMENT_RECEIPT.json').write_text(json.dumps(receipt()))
    def tearDown(self):self.ledger.db.close();self.tmp.cleanup()
    def claim(self):return self.ledger.apply('claim','SD|a','codex',self.snap,'user approved fixture')
    def test_claim(self):self.assertEqual(self.claim()['next_stage'],'learning')
    def test_no_approval(self):self.assertRaises(ValueError,self.ledger.apply,'claim','SD|a','codex',self.snap,'')
    def test_other_brand(self):self.assertRaises(ValueError,self.ledger.apply,'claim','OTHER|a','codex',self.snap,'approved')
    def test_one_active(self):self.claim();self.assertRaises(ValueError,self.ledger.apply,'claim','SD|b','antigravity',self.snap,'approved')
    def test_wrong_owner(self):self.claim();self.assertRaises(ValueError,self.ledger.apply,'pause','SD|a','antigravity')
    def test_wrong_stage(self):self.claim();self.assertRaises(ValueError,self.ledger.apply,'checkpoint','SD|a','codex',stage='script',path=self.art)
    def test_switch(self):
        self.claim();self.ledger.apply('checkpoint','SD|a','codex',stage='learning',path=self.art);self.ledger.apply('pause','SD|a','codex');r=self.ledger.apply('resume','SD|a','antigravity');self.assertEqual((r['owner'],r['next_stage']),('antigravity','script'))
    def test_tamper(self):
        self.claim();self.ledger.apply('checkpoint','SD|a','codex',stage='learning',path=self.art);self.ledger.apply('pause','SD|a','codex');self.art.write_text('changed');self.assertRaises(ValueError,self.ledger.apply,'resume','SD|a','antigravity')
    def test_complete(self):
        self.claim()
        for s in STAGES:
            p=self.root/(s+'.txt');p.write_text(s);self.ledger.apply('checkpoint','SD|a','codex',stage=s,path=p)
        self.assertEqual(self.ledger.get('SD|a')['status'],'complete');self.assertRaises(ValueError,self.ledger.apply,'resume','SD|a','antigravity')
    def test_recover(self):
        self.claim();self.assertRaises(ValueError,self.ledger.apply,'recover','SD|a','antigravity');r=self.ledger.apply('recover','SD|a','antigravity',approval='user confirmed old agent and renderer stopped');self.assertEqual(r['status'],'paused');self.assertEqual(self.ledger.apply('resume','SD|a','antigravity')['owner'],'antigravity')
    def test_missing_experiment_blocks_learning(self):
        self.claim()
        (self.root/'EXPERIMENT_RECEIPT.json').unlink()
        with self.assertRaises(OSError):
            self.ledger.apply('checkpoint','SD|a','codex',stage='learning',path=self.art)
        self.assertEqual(self.ledger.get('SD|a')['stage'], 0)

    def test_experiment_receipt_is_hashed_across_handoff(self):
        self.claim()
        self.ledger.apply('checkpoint','SD|a','codex',stage='learning',path=self.art)
        self.ledger.apply('pause','SD|a','codex')
        (self.root/'EXPERIMENT_RECEIPT.json').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'receipt changed'):
            self.ledger.apply('resume','SD|a','antigravity')

    def test_reused_artifact(self):
        self.claim();self.ledger.apply('checkpoint','SD|a','codex',stage='learning',path=self.art);self.assertRaises(ValueError,self.ledger.apply,'checkpoint','SD|a','codex',stage='script',path=self.art)
    def test_outside(self):self.claim();self.assertRaises(ValueError,self.ledger.apply,'checkpoint','SD|a','codex',stage='learning',path=Path(__file__))
    def test_duplicate_job(self):self.claim();self.ledger.apply('pause','SD|a','codex');self.assertRaises(sqlite_error,self.claim)
import sqlite3
sqlite_error=sqlite3.IntegrityError
