"""Offline plan lint, not video inspection or release certification."""
import argparse, hashlib, json, math, sys
from pathlib import Path

KINDS={'proof','action','response','payoff','explanation','orientation','recap','decorative'}
REVIEWS={'narration_complete','caption_alignment','mobile_layout','motion_purpose'}
STATUS={'PASS','FAIL','UNKNOWN'}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def num(x): return type(x) in (int,float) and math.isfinite(x)
def nonempty(x): return isinstance(x,str) and bool(x.strip())
def unique_strings(x): return isinstance(x,list) and all(nonempty(v) for v in x) and len(set(x))==len(x)
def validate(p, base=Path('.')):
    if not isinstance(p,dict): raise ValueError('plan must be object')
    checks={}; notes=[]
    def check(k,s,n): checks[k]={'status':s,'detail':n}
    def status(ok): return 'PASS' if ok else 'FAIL'
    if p.get('schema_version')!=1 or not all(nonempty(p.get(k)) for k in ('episode','variant','promise')) or p.get('format') not in {'tutorial','reveal','showcase'} or p.get('timeline_basis') not in {'planned','observed'}: raise ValueError('invalid plan identity')
    d=p.get('duration_seconds'); scenes=p.get('scenes'); claims=p.get('claims'); reviews=p.get('review'); cta=p.get('cta')
    if not num(d) or d<=0 or not isinstance(scenes,list) or not scenes or not isinstance(claims,list) or not isinstance(reviews,dict) or not isinstance(cta,dict): raise ValueError('invalid duration or missing sections')
    ids=set(); opened=set(); resolved=set(); claimids=set(); evidence={}; structural=True; loop_ok=True; coverage=True; proof_times=[]; decorative=0; meaningful=0; holds=0; referenced=set(); scene_details=[]
    for c in claims:
        if not isinstance(c,dict) or not nonempty(c.get('id')) or c['id'] in claimids or not nonempty(c.get('text')) or c.get('status') not in STATUS or c.get('evidence_type') not in {'actual_run','platform_record','primary_source','illustrative_only'}: raise ValueError('invalid or duplicate claim')
        cid=c['id'];claimids.add(cid); st=c['status'];path=c.get('artifact_path'); digest=c.get('sha256')
        if st=='PASS':
            if c['evidence_type']=='illustrative_only' or not nonempty(path) or not nonempty(digest): st='FAIL'
            else:
                f=base/path
                if not f.is_file() or sha(f)!=digest: st='FAIL'
        evidence[cid]=st
    last=0
    for sc in scenes:
        if not isinstance(sc,dict) or not nonempty(sc.get('id')) or sc['id'] in ids: raise ValueError('invalid or duplicate scene ID')
        ids.add(sc['id']); a,b=sc.get('start'),sc.get('end'); events=sc.get('events')
        if not num(a) or not num(b) or not 0<=a<b<=d+0.05 or not isinstance(events,list) or not unique_strings(sc.get('opens')) or not unique_strings(sc.get('resolves')): raise ValueError('invalid scene timeline/events/loops')
        coverage &= abs(a-last)<=0.05; last=b
        structural &= all(nonempty(sc.get(k)) for k in ('purpose','focus','narration','exit_condition'))
        times=[]; scene_meaningful=[]
        for e in events:
            if not isinstance(e,dict) or e.get('kind') not in KINDS or not num(e.get('time')) or not a<=e['time']<=b or not nonempty(e.get('detail')): raise ValueError('invalid event')
            t=e['time']; times.append(t)
            cid=e.get('claim_id')
            if cid is not None:
                if cid not in claimids: raise ValueError('unknown claim reference')
                referenced.add(cid)
            if e['kind']=='proof':
                if cid is None: raise ValueError('proof requires claim_id')
                if evidence[cid]=='PASS': proof_times.append(t)
            if e['kind']=='decorative': decorative+=1
            else: meaningful+=1; scene_meaningful.append(t)
        if times!=sorted(times): raise ValueError('events out of order')
        for l in sc['opens']:
            if l in opened: loop_ok=False
            opened.add(l)
        for l in sc['resolves']:
            if l not in opened or l in resolved: loop_ok=False
            resolved.add(l)
        # No automatic rejection based solely on hold length; require a reason for long gaps.
        ts=[a]+scene_meaningful+[b]; gap=max(y-x for x,y in zip(ts,ts[1:]))
        if gap>=2:
            holds+=1
            if not nonempty(sc.get('hold_reason')): structural=False
        if not scene_meaningful: structural=False
        scene_details.append({'id':sc['id'],'longest_planned_meaningful_gap_seconds':round(gap,3)})
    coverage &= abs(last-d)<=0.05
    check('timeline',status(coverage),'Scene coverage must be continuous and match duration within 50ms.')
    check('scene_contracts',status(structural),'Every scene needs meaningful content, purpose, focus, narration, exit and long-hold rationale.')
    check('curiosity_closure',status(loop_ok and opened==resolved),'All declared loops must be resolved once.')
    check('claim_evidence','FAIL' if 'FAIL' in evidence.values() or claimids-referenced else 'UNKNOWN' if not evidence or 'UNKNOWN' in evidence.values() else 'PASS','Declared claim artifacts must be hash-bound and referenced; authenticity needs human review.')
    check('opening_proof','PASS' if proof_times and min(proof_times)<=3 else 'UNKNOWN' if any(v=='UNKNOWN' for v in evidence.values()) else 'FAIL','Early verified proof is a house planning target; proof authenticity not established by this tool.')
    check('meaningful_progression',status(meaningful>0 and structural),'Meaningful planned events, not pixel changes; no cut quota.')
    mode=cta.get('mode'); fulfillment=cta.get('fulfillment')
    if mode not in {'none','resource'} or fulfillment not in STATUS: raise ValueError('invalid CTA')
    if mode=='none': check('cta_contract','PASS','No resource promise declared; verify against actual narration separately.')
    else:
        keyword=cta.get('keyword'); resource=cta.get('resource'); proof=cta.get('artifact_path'); digest=cta.get('sha256')
        if not nonempty(keyword) or not nonempty(resource): check('cta_contract','FAIL','Resource CTA requires keyword and resource.')
        elif fulfillment=='PASS' and (not nonempty(proof) or not nonempty(digest) or not (base/proof).is_file() or sha(base/proof)!=digest): check('cta_contract','FAIL','Claimed fulfillment has no matching evidence artifact.')
        else: check('cta_contract',fulfillment,'Fulfillment is an attestation; live receipt requires independent authorized verification.')
    if set(reviews)!=REVIEWS or any(v not in STATUS for v in reviews.values()): raise ValueError('missing/invalid review keys')
    for k,v in reviews.items(): check(k,v,'Plan author attestation only; independently review final encoded video.')
    return {'schema_version':1,'episode':p['episode'],'variant':p['variant'],'timeline_basis':p['timeline_basis'],'decision':'PLAN_PASS_NOT_RELEASE' if all(x['status']=='PASS' for x in checks.values()) else 'PLAN_BLOCKED','checks':checks,'diagnostics':{'meaningful_events':meaningful,'decorative_events':decorative,'scenes_with_gap_ge_2s':holds,'earliest_hash_bound_proof_seconds':min(proof_times) if proof_times else None,'scene_details':scene_details},'limitations':['Plan lint and attestations only; no media decoding, listening, evidence authentication or audience measurement.','Use independent review and existing QA V2 release.']}

def load(path):
    p=Path(path); r=validate(json.loads(p.read_text(encoding='utf-8')),p.parent);r['plan_sha256']=sha(p);return r

def compare(a,b):
    if a['episode']!=b['episode'] or a['timeline_basis']!=b['timeline_basis'] or set(a['checks'])!=set(b['checks']): raise ValueError('incompatible episode, timeline basis or checks')
    if a['variant']==b['variant'] or a['plan_sha256']==b['plan_sha256']: raise ValueError('same plan/variant')
    aa={k:v['status'] for k,v in a['checks'].items()};bb={k:v['status'] for k,v in b['checks'].items()}
    fixed=[k for k in aa if aa[k]=='FAIL' and bb[k]=='PASS']; verified=[k for k in aa if aa[k]=='UNKNOWN' and bb[k]=='PASS']; regressions=[k for k in aa if (aa[k]=='PASS' and bb[k]!='PASS') or (aa[k]=='UNKNOWN' and bb[k]=='FAIL')]; blockers=[k for k,v in bb.items() if v!='PASS']
    return {'decision':'PLAN_REGRESSION' if regressions else 'PLAN_BLOCKED' if blockers else 'PLAN_STRUCTURAL_IMPROVEMENT_NOT_RELEASE' if fixed else 'PLAN_PASS_NO_PROVEN_IMPROVEMENT','fixed':fixed,'newly_verified':verified,'regressions':regressions,'blockers':blockers,'baseline':a,'candidate':b,'limitation':'Plan-only comparison; no actual video or audience improvement proven.'}

def main():
    ap=argparse.ArgumentParser(description=__doc__); sp=ap.add_subparsers(dest='cmd',required=True)
    v=sp.add_parser('validate');v.add_argument('--plan',required=True);v.add_argument('--out',required=True)
    c=sp.add_parser('compare');c.add_argument('--baseline',required=True);c.add_argument('--candidate',required=True);c.add_argument('--out',required=True)
    x=ap.parse_args()
    try:
        r=load(x.plan) if x.cmd=='validate' else compare(load(x.baseline),load(x.candidate));out=Path(x.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(r['decision']);return 0 if r['decision'] in {'PLAN_PASS_NOT_RELEASE','PLAN_STRUCTURAL_IMPROVEMENT_NOT_RELEASE','PLAN_PASS_NO_PROVEN_IMPROVEMENT'} else 2
    except (ValueError,TypeError,KeyError,OSError) as e: print(f'ERROR: {e}',file=sys.stderr);return 3
if __name__=='__main__': sys.exit(main())
