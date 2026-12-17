"""Rank supplied observations offline; never connects to Instagram."""
import argparse,csv,statistics,sys
from datetime import datetime,timedelta
from pathlib import Path
FIELDS=['handle','reel_url','published_at','observed_at','metric','count','source_url','eligible','notes']
EXTRA=['age_days','baseline_n','baseline_median','ratio','status','warning']
def dt(value):
    x=datetime.fromisoformat(value.replace('Z','+00:00'))
    if x.tzinfo is None: raise ValueError('timestamp requires timezone')
    return x

def bucket(a):
    return 1 if 2<=a<=7 else 2 if 7<a<=14 else 3 if 14<a<=30 else None

def rank(rows):
    latest={}
    for i,row in enumerate(rows,2):
        try:
            r={k:row.get(k,'').strip() for k in FIELDS}
            r['handle']=r['handle'].lower().lstrip('@')
            if not r['handle'] or not r['reel_url'].startswith('https://') or not r['source_url'].startswith('https://'): raise ValueError('missing handle or https evidence URLs')
            r['metric']=r['metric'].lower()
            if r['metric'] not in ('views','plays'): raise ValueError('metric must be views or plays')
            r['eligible']=r['eligible'].lower()
            if r['eligible'] not in ('yes','no'): raise ValueError('eligible must be yes or no')
            r['count']=int(r['count'])
            if r['count']<0: raise ValueError('negative count')
            p,o=dt(r['published_at']),dt(r['observed_at'])
            a=(o-p).total_seconds()/86400
            if a<0: raise ValueError('observation precedes publication')
            r.update(_o=o,_age=a,_bucket=bucket(a),_p=p)
            key=(r['reel_url'].split('?')[0].rstrip('/'),r['metric'])
            if key in latest:
                old=latest[key]
                if old['handle']!=r['handle'] or old['_p']!=p: raise ValueError('inconsistent identity for same reel')
                if old['_o']==o and (old['count']!=r['count'] or old['eligible']!=r['eligible']): raise ValueError('conflicting same-time snapshot')
            if key not in latest or o>latest[key]['_o']: latest[key]=r
        except (ValueError,TypeError,AttributeError) as e: raise ValueError(f'CSV row {i}: {e}') from e
    result=[]
    for key,r in latest.items():
        out={k:r[k] for k in FIELDS};out.update(age_days=round(r['_age'],3),baseline_n=0,baseline_median='',ratio='',status='',warning='')
        if r['eligible']=='no': out['status']='excluded'
        elif r['_bucket'] is None: out['status']='too_early' if r['_age']<2 else 'stale'
        else:
            base=[v['count'] for k,v in latest.items() if k!=key and v['handle']==r['handle'] and v['metric']==r['metric'] and v['eligible']=='yes' and v['_bucket']==r['_bucket'] and v['count']>0 and abs(v['_o']-r['_o'])<=timedelta(hours=24)]
            out['baseline_n']=len(base)
            if len(base)<8: out['status']='insufficient_baseline'
            else:
                m=statistics.median(base);q=r['count']/m
                out.update(baseline_median=m,ratio=round(q,4),status='breakout' if q>=10 else 'high' if q>=5 else 'promising' if q>=3 else 'normal',warning='low_baseline' if m<1000 else '')
        result.append(out)
    return sorted(result,key=lambda x:(x['ratio']!='',x['ratio'] if x['ratio']!='' else -1,x['count']),reverse=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);args=p.parse_args()
    if args.output.resolve()==args.input.resolve(): p.error('input and output must differ')
    try:
        with args.input.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not set(FIELDS).issubset(reader.fieldnames or []): raise ValueError('missing required CSV columns')
            result=rank(list(reader))
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS+EXTRA);writer.writeheader();writer.writerows(result)
    except (OSError,ValueError) as e: p.exit(2,f'Error: {e}\n')
    print(f'{len(result)} observations; {sum(r["ratio"]!="" for r in result)} scored. Output: {args.output}')
if __name__=='__main__': main()
