import unittest,tempfile,json,copy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import qa
P=qa.load(qa.ROOT/'policy.json')
class QA(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.d=Path(self.tmp.name)
 def tearDown(self): self.tmp.cleanup()
 def srt(self,text): f=self.d/'x.srt';f.write_text(text,encoding='utf-8');return f
 def test_good_caption(self):
  c,m=qa.captions(self.srt('1\n00:00:00,000 --> 00:00:02,000\nTask select karo.'),3,P['captions']);self.assertEqual(qa.verdict(c),'PASS')
 def test_fast_caption(self):
  c,m=qa.captions(self.srt('1\n00:00:00,000 --> 00:00:01,000\nThis line reads too fast.'),3,P['captions']);self.assertEqual(qa.verdict(c),'FAIL')
 def test_overlap(self):
  c,m=qa.captions(self.srt('1\n00:00:00,000 --> 00:00:02,000\nHi\n\n2\n00:00:01,000 --> 00:00:03,000\nHello'),3,P['captions']);self.assertEqual(qa.verdict(c),'FAIL')
 def test_missing(self): self.assertEqual(qa.verdict(qa.captions(None,10,P['captions'])[0]),'BLOCKED')
 def test_beyond_duration(self): self.assertEqual(qa.verdict(qa.captions(self.srt('1\n00:00:00,000 --> 00:00:04,000\nHi'),3,P['captions'])[0]),'FAIL')
 def test_empty_caption(self): self.assertEqual(qa.verdict(qa.captions(self.srt('1\n00:00:00,000 --> 00:00:02,000\n'),3,P['captions'])[0]),'FAIL')
 def test_review_hash(self):
  f=self.d/'review.json';ev=self.d/'proof.txt';ev.write_text('review evidence');r={'video_sha256':'video','checks':{'hook_proof':{'status':'PASS','reviewer':'QA','notes':'inspected','timecodes':['0–2'],'artifacts':[{'path':'proof.txt','sha256':qa.sha(ev)}]}}};qa.save(f,r);self.assertEqual(qa.reviews(f,'video',P)[0]['status'],'PASS');ev.write_text('changed');self.assertEqual(qa.reviews(f,'video',P)[0]['status'],'UNKNOWN');self.assertEqual(qa.reviews(f,'other',P)[0]['status'],'UNKNOWN')
 def test_ep018(self):
  f=qa.load(qa.ROOT/'fixtures/EP018_findings.json');self.assertEqual(len(f['regressions']),10);self.assertTrue(qa.parse_srt(qa.ROOT/'fixtures/EP018_descript_transcript.srt')[-1]['lines'][-1].endswith('तो'));self.assertEqual(f['release'],'FAIL')
 def reports(self):
  b={'schema':'reelqa/2','episode':'X','policy_sha256':qa.sha(qa.ROOT/'policy.json'),'policy_version':P['version'],'engine_sha256':qa.sha(qa.ROOT/'qa.py'),'video_sha256':'a'*64,'caption_sha256':'c'*64,'review_sha256':'d'*64,'checks':[qa.check(k,'PASS','synthetic') for k in qa.TECH_CHECKS+tuple(P['review_checks'])],'release':'FAIL','metrics':{'duration':27,'fps':30,'decoded_frames':810,'black_frames':0,'audio':{'stream_hash':'same','lufs':-15,'true_peak_dbtp':-1},'captions':{'cue_count':10,'violation_count':0,'max_cps':16}},'audience_validation':'UNTESTED'};b['checks'][-2]['status']='FAIL';c=copy.deepcopy(b);c['video_sha256']='b'*64;c['checks'][-2]['status']='PASS';c['release']='PASS';return b,c
 def test_comparison_accept(self):
  b,c=self.reports();self.assertEqual(qa.compare_reports(b,c,True)['decision'],'ACCEPT')
 def test_comparison_regress(self):
  b,c=self.reports();c['checks'][-1]['status']='UNKNOWN';c['release']='BLOCKED';self.assertEqual(qa.compare_reports(b,c)['decision'],'REJECT_REGRESSION')
 def test_comparison_incompatible(self):
  b,c=self.reports();c['policy_sha256']='different';self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_comparison_audio(self):
  b,c=self.reports();c['metrics']['audio']['stream_hash']='different';self.assertEqual(qa.compare_reports(b,c,True)['decision'],'REJECT_REGRESSION')
 def test_no_improvement(self):
  b,c=self.reports();self.assertEqual(qa.compare_reports(c,c)['decision'],'PASS_NO_PROVEN_IMPROVEMENT')
 def test_unknown_not_release(self):
  b,c=self.reports();c['checks'][-2]['status']='UNKNOWN';c['release']='BLOCKED';self.assertNotEqual(qa.compare_reports(b,c)['decision'],'ACCEPT')
 def test_omitted_gates(self):
  b,c=self.reports();b['checks'].pop();c['checks'].pop();self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_same_hash_no_improvement(self):
  b,c=self.reports();c['video_sha256']=b['video_sha256'];self.assertEqual(qa.compare_reports(b,c)['decision'],'PASS_NO_PROVEN_IMPROVEMENT')
 def test_fake_caption_pass(self):
  b,c=self.reports();c['caption_sha256']=None;self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_fake_review_pass(self):
  b,c=self.reports();c['review_sha256']=None;self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_fake_black_pass(self):
  b,c=self.reports();c['metrics']['black_frames']=1;self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_wrong_engine(self):
  b,c=self.reports();c['engine_sha256']='e'*64;self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_both_fake_policy(self):
  b,c=self.reports();b['policy_sha256']=c['policy_sha256']='e'*64;self.assertRaises(ValueError,qa.compare_reports,b,c)
 def test_bad_clock(self):
  c,m=qa.captions(self.srt('1\n00:00:61,000 --> 00:01:04,000\nHi'),70,P['captions']);self.assertEqual(qa.verdict(c),'FAIL')
 def test_nonfinite_json(self):
  f=self.d/'x.json';f.write_text('{"x": NaN}');self.assertRaises(ValueError,qa.load,f)
 def test_duplicate_json(self):
  f=self.d/'x.json';f.write_text('{"x": 1, "x": 2}');self.assertRaises(ValueError,qa.load,f)
if __name__=='__main__':unittest.main()
