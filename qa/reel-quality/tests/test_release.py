import copy, tempfile, unittest, sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import qa
import test_qa
class Release(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.d=Path(self.tmp.name)
        self.b=self.d/'baseline.mp4'; self.c=self.d/'candidate.mp4';self.b.write_bytes(b'baseline');self.c.write_bytes(b'candidate')
        self.br,self.cr=test_qa.QA.reports(self);self.br['video_sha256']=qa.sha(self.b);self.cr['video_sha256']=qa.sha(self.c)
        self.rp=self.d/'baseline.json';qa.save(self.rp,self.br)
        self.m=self.d/'manifest.json';qa.save(self.m,{'episode':'X','baseline':{'video':'baseline.mp4','report':'baseline.json'},'candidate':{'video':'candidate.mp4'}})
        self.a=SimpleNamespace(manifest=self.m,policy=qa.ROOT/'policy.json',expected_policy_sha256=qa.sha(qa.ROOT/'policy.json'),expected_engine_sha256=qa.sha(qa.ROOT/'qa.py'),expected_baseline_sha256=qa.sha(self.b),expected_baseline_report_sha256=qa.sha(self.rp),preserve_audio=True,out=self.d/'output.json')
    def tearDown(self):self.tmp.cleanup()
    def test_pin_baseline(self):
        self.b.write_bytes(b'tampered');self.assertRaises(ValueError,qa.release,self.a)
    def test_pin_report(self):
        self.rp.write_bytes(b'tampered');self.assertRaises(ValueError,qa.release,self.a)
    def test_pin_engine(self):
        self.a.expected_engine_sha256='0'*64;self.assertRaises(ValueError,qa.release,self.a)
    def test_pin_policy(self):
        self.a.expected_policy_sha256='0'*64;self.assertRaises(ValueError,qa.release,self.a)
    def test_fresh_baseline_drift(self):
        changed=copy.deepcopy(self.br);changed['checks'][-1]['detail']='changed evidence'
        with patch.object(qa,'build_report',return_value=changed):self.assertRaises(ValueError,qa.release,self.a)
    def test_fresh_release_mocked(self):
        with patch.object(qa,'build_report',side_effect=[self.br,self.cr]):self.assertEqual(qa.release(self.a),0)
        self.assertEqual(qa.load(self.a.out)['verification'],'FRESH_FILE_AUDIT')
