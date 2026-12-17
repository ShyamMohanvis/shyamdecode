#!/usr/bin/env python3
"""Descriptive audience comparison; never infer causal uplift or statistical significance."""
import argparse,sys
from pathlib import Path
import qa
COUNTS=('reach','plays','shares','saves','eligible_comments','confirmed_resource_dms')
def compare(b,c,p):
    for field in ['episode','window_hours','placement','population_definition','metric_definition','experiment_id']:
        if not b.get(field) or b.get(field)!=c.get(field): raise ValueError('Unmatched/missing '+field)
    for d in (b,c):
        if not qa.finite_num(d['window_hours']) or d['window_hours']<=0: raise ValueError('Invalid observation window')
        for k in COUNTS:
            v=d.get(k)
            if v is not None and (type(v) is not int or v<0): raise ValueError('Invalid count '+k)
        for k in ('duration_seconds','total_watch_seconds'):
            v=d.get(k)
            if v is not None and (not qa.finite_num(v) or v<0 or (k=='duration_seconds' and v==0)):raise ValueError('Invalid '+k)
        if d.get('confirmed_resource_dms') is not None and d.get('eligible_comments') is not None and d['confirmed_resource_dms']>d['eligible_comments']:raise ValueError('Confirmed unique DMs exceed eligible unique comments')
    # Missing evidence and placeholders never produce a positive audience verdict.
    def identity(d):
        return all(isinstance(d.get(k),str) and d[k].strip() and 'REPLACE' not in d[k] for k in ('variant_id','media_id','experiment_id','population_definition','metric_definition')) and qa.is_hash(d.get('video_sha256')) and qa.is_hash(d.get('source_sha256'))
    ids=all(identity(d) for d in (b,c))
    if ids and any(b[k]==c[k] for k in ('variant_id','media_id','video_sha256')):raise ValueError('Same variant, post or encoded video cannot establish video improvement')
    def ratio(d,n,den):
        x,y=d.get(n),d.get(den)
        return x/y if qa.finite_num(x) and qa.finite_num(y) and y>0 else None
    def metrics(d):
        watch=ratio(d,'total_watch_seconds','plays');duration=d.get('duration_seconds');fraction=watch/duration if watch is not None and qa.finite_num(duration) and duration>0 else None
        return {'avg_watch_fraction':fraction,'shares_per_reach':ratio(d,'shares','reach'),'saves_per_reach':ratio(d,'saves','reach'),'successful_dm_per_eligible':ratio(d,'confirmed_resource_dms','eligible_comments')}
    x,y=metrics(b),metrics(c);rows={k:{'baseline':v,'candidate':y[k],'delta':y[k]-v if v is not None and y[k] is not None else None} for k,v in x.items()}
    adequate=all(type(d.get('reach')) is int and d['reach']>=p['min_reach_per_variant'] for d in (b,c));known=all(r['delta'] is not None for r in rows.values());primary=rows[p['primary_metric']]['delta'];guardrails=[k for k in p['guardrails'] if rows[k]['delta'] is not None and rows[k]['delta']<0]
    return {'metrics':rows,'sample_target_met':adequate,'distinct_variant_provenance_supplied':ids,'guardrail_declines':guardrails,'decision':'INSUFFICIENT_DATA' if not adequate or not known or not ids else 'DESCRIPTIVE_IMPROVEMENT' if primary>0 and not guardrails else 'TRADEOFF_OR_NO_IMPROVEMENT','note':'Aggregate descriptive comparison only; source hashes and metadata are attestations, not authentication. Watch fraction may exceed 1 due to replay. No significance or causal claims.'}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--baseline',required=True);ap.add_argument('--candidate',required=True);ap.add_argument('--policy',default=str(qa.ROOT/'policy.json'));ap.add_argument('--out',required=True);a=ap.parse_args()
    try:
        r=compare(qa.load(a.baseline),qa.load(a.candidate),qa.load(a.policy)['audience']);qa.save(a.out,r);print(r['decision']);sys.exit(0 if r['decision']=='DESCRIPTIVE_IMPROVEMENT' else 2)
    except Exception as e:print('ERROR:',e,file=sys.stderr);sys.exit(3)
