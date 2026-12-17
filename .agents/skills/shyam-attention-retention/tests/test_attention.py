import copy, json, tempfile, unittest, sys, hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from attention_check import validate, compare
class Tests(unittest.TestCase):
 def setUp(self): self.p=json.loads((R/'fixtures/plan_template.json').read_text())
 def test_template_blocked(self): self.assertEqual(validate(self.p)['decision'],'PLAN_BLOCKED')
 def test_timeline_gap(self): self.p['scenes'][1]['start']=4.2;self.assertEqual(validate(self.p)['checks']['timeline']['status'],'FAIL')
 def test_loop_unresolved(self): self.p['scenes'][1]['resolves']=[];self.assertEqual(validate(self.p)['checks']['curiosity_closure']['status'],'FAIL')
 def test_duplicate_loop(self): self.p['scenes'][2]['opens']=['L1'];self.assertEqual(validate(self.p)['checks']['curiosity_closure']['status'],'FAIL')
 def test_missing_hold_reason(self): self.p['scenes'][1]['hold_reason']='';self.assertEqual(validate(self.p)['checks']['scene_contracts']['status'],'FAIL')
 def test_bad_event(self): self.p['scenes'][0]['events'][0]['time']=999;self.assertRaises(ValueError,validate,self.p)
 def test_unknown_claim(self): self.p['scenes'][0]['events'][0]['claim_id']='fake';self.assertRaises(ValueError,validate,self.p)
 def test_fake_proof(self): self.p['claims'][0]['status']='PASS';self.assertEqual(validate(self.p)['checks']['claim_evidence']['status'],'FAIL')
 def test_illustration_not_proof(self): self.p['claims'][0].update(status='PASS',evidence_type='illustrative_only');self.assertEqual(validate(self.p)['checks']['claim_evidence']['status'],'FAIL')
 def test_missing_review(self): self.p['review'].pop('mobile_layout');self.assertRaises(ValueError,validate,self.p)
 def test_cta_missing_proof(self): self.p['cta']={'mode':'resource','keyword':'WORKFLOW','resource':'guide','fulfillment':'PASS'};self.assertEqual(validate(self.p)['checks']['cta_contract']['status'],'FAIL')
 def test_decorative_not_meaningful(self): self.p['scenes'][2]['events'][0]['kind']='decorative';self.assertEqual(validate(self.p)['checks']['meaningful_progression']['status'],'FAIL')
 def test_good_synthetic(self):
  with tempfile.TemporaryDirectory() as t:
   f=Path(t)/'proof.txt';f.write_text('Synthetic fixture, not actual evidence');self.p['claims'][0].update(status='PASS',artifact_path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest());self.p['review']={k:'PASS' for k in self.p['review']};self.assertEqual(validate(self.p,Path(t))['decision'],'PLAN_PASS_NOT_RELEASE');f.write_text('changed');self.assertEqual(validate(self.p,Path(t))['checks']['claim_evidence']['status'],'FAIL')
 def pair(self):
  a=validate(self.p);b=copy.deepcopy(a);a.update(variant='baseline',plan_sha256='a');b.update(variant='candidate',plan_sha256='b');return a,b
 def test_duplicate_variant(self): a,b=self.pair();b['variant']=a['variant'];self.assertRaises(ValueError,compare,a,b)
 def test_noncomparable(self): a,b=self.pair();b['timeline_basis']='observed';self.assertRaises(ValueError,compare,a,b)
 def test_new_verification_not_improvement(self): a,b=self.pair();[v.update(status='PASS') for v in b['checks'].values()];self.assertEqual(compare(a,b)['decision'],'PLAN_PASS_NO_PROVEN_IMPROVEMENT')
 def test_regression(self): a,b=self.pair();b['checks']['timeline']['status']='FAIL';self.assertEqual(compare(a,b)['decision'],'PLAN_REGRESSION')
 def test_fixed(self): a,b=self.pair();a['checks']['timeline']['status']='FAIL';[v.update(status='PASS') for v in b['checks'].values()];self.assertEqual(compare(a,b)['decision'],'PLAN_STRUCTURAL_IMPROVEMENT_NOT_RELEASE')
if __name__=='__main__': unittest.main()
