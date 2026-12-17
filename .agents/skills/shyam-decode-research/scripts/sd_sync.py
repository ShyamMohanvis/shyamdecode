import argparse, json, os, sys
from pathlib import Path
from datetime import datetime, timezone, timedelta
from tempfile import NamedTemporaryFile
SKILL=Path(__file__).resolve().parents[1]
CONFIG=json.loads((SKILL/'brand.json').read_text(encoding='utf-8'))
SCOPE='https://www.googleapis.com/auth/spreadsheets.readonly'
LOCAL_CACHE=Path(os.environ.get('LOCALAPPDATA', Path.home()))/'ShyamDecode'/'Research'/'sd_snapshot.json'


def save_snapshot(doc, output):
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=output.parent, delete=False) as stream:
        temp=Path(stream.name)
        try:
            json.dump(doc, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            temp.replace(output)
        finally:
            stream.close()
            temp.unlink(missing_ok=True)


def summarize_live_analytics(doc, now):
    from validate_learning import ACCOUNT, SOURCE, WORKBOOK, compare_observations, timestamp
    evidence=doc['learning_analytics']
    analytics=evidence['analytics']
    if analytics['workbook_id']!=WORKBOOK or analytics['source']!=SOURCE or analytics['health']!='Healthy':
        raise ValueError('Wrong or incomplete SD analytics source')
    fetched=timestamp(analytics['fetched_at'])
    completed=timestamp(analytics['completed_at'])
    rows=evidence['prior_observations']
    compare_observations(rows)
    fresh=timedelta(0)<=now-fetched<=timedelta(hours=24) and timedelta(0)<=fetched-completed<=timedelta(hours=48) and now-completed<=timedelta(hours=48)
    return {'account':ACCOUNT,'source':SOURCE,'health':analytics['health'],'source_fresh':fresh,
            'completed_at':completed.isoformat(),'fetched_at':fetched.isoformat(),'observations':len(rows)}

def column(n):
    s=''
    while n: n,r=divmod(n-1,26);s=chr(65+r)+s
    return s

def validate(doc,now=None):
    now=now or datetime.now(timezone.utc)
    if doc.get('spreadsheet_id')!=CONFIG['spreadsheet_id']: raise ValueError('Wrong spreadsheet ID')
    tabs=doc.get('tabs',{})
    for name,header in CONFIG['headers'].items():
        rows=tabs.get(name)
        if not isinstance(rows,list) or not rows or rows[0]!=header: raise ValueError('Wrong/missing header: '+name)
    if len(tabs['Master Dashboard'])<2 or tabs['Master Dashboard'][1][:2]!=['Brand ID','SD']: raise ValueError('Brand ID mismatch')
    roster=[r for r in tabs['Competitor Tracker'][1:] if r and r[0]]
    if len(roster)!=25: raise ValueError('Roster count mismatch')
    for region,handles in CONFIG['competitors'].items():
        got=[r[0] for r in roster if len(r)>1 and r[1]==region]
        if sorted(got)!=sorted(handles): raise ValueError('Roster mismatch: '+region)
    for name in CONFIG['headers']:
        if name in ('Master Dashboard','Competitor Tracker'): continue
        keys=set()
        for row in tabs[name][1:]:
            if not row or not row[0]: continue
            key=row[0]
            if not isinstance(key,str) or not key.startswith('SD|'): raise ValueError('Foreign key: '+name)
            if key in keys: raise ValueError('Duplicate key: '+name+' '+key)
            keys.add(key)
    fetched=datetime.fromisoformat(doc['fetched_at'].replace('Z','+00:00'))
    if fetched.tzinfo is None: raise ValueError('Timestamp must have timezone')
    age=(now-fetched).total_seconds()/3600
    fresh=0<=age<=CONFIG['max_snapshot_age_hours']
    reports=[r for r in tabs['Daily Research'][1:] if r and r[0]]
    saved=[r for r in reports if len(r)>=10 and str(r[9]).strip().lower() in ('saved','verified','saved and verified','export verified','historical import')]
    latest=max((str(r[1]) for r in saved if len(r)>1),default=None)
    # Conservative: today's or yesterday's IST date is required in addition to a fresh snapshot.
    ist=timezone(timedelta(hours=5,minutes=30)); local_date=now.astimezone(ist).date()
    try: report_fresh=latest is not None and 0 <= (local_date-datetime.fromisoformat(latest).date()).days <= 1
    except ValueError: report_fresh=False
    ready=[r[0] for r in tabs['Trial Reel Ideas'][1:] if len(r)>9 and r[0] and r[9]=='Ready']
    analytics=doc.get('analytics'); audit=validate_analytics(analytics,now) if analytics is not None else {'status':'unavailable','media_rows':0,'limitations':['Production data not supplied; no attributed learning.']}
    readback=summarize_live_analytics(doc,now) if 'learning_analytics' in doc else None
    if readback:
        audit={'status':'available' if readback['source_fresh'] else 'stale_or_unverified',
               'media_rows':readback['observations'],'source_fresh':readback['source_fresh'],
               'snapshot_fresh':fresh,
               'limitations':['Cumulative media observations. Comparable age windows and Trial status require independent verification.']}
    result={'analytics':audit,'brand':'SD','snapshot_fresh':fresh,'latest_verified_report_date':latest,'report_fresh':report_fresh,'ready_ids':ready if fresh and report_fresh else [],'research_candidate_count':sum(1 for r in tabs['Trial Reel Ideas'][1:] if len(r)>9 and r[9]=='Research'),'owned_analytics_rows':sum(1 for r in tabs['Trial Performance'][1:] if r and r[0]),'warning':'Queue readiness is not source/rights verification or user approval. Unknown export status is not verified.'}
    if readback:
        result['analytics_readback']=readback
    return result

def validate_analytics(a,now=None):
    now=now or datetime.now(timezone.utc)
    if a.get('spreadsheet_id')!=CONFIG['analytics_id']: raise ValueError('Wrong production spreadsheet ID')
    tabs=a.get('tabs',{})
    if not set(tabs).issubset(CONFIG['analytics_headers']): raise ValueError('Unapproved analytics tab')
    for n,rows in tabs.items():
        if not rows or rows[0]!=CONFIG['analytics_headers'][n]: raise ValueError('Production header mismatch: '+n)
    ir=tabs.get('Instagram_Performance',[])[1:]
    if any(len(r)<4 or r[1]!=CONFIG['handle'] for r in ir): raise ValueError('Non-SD analytics row')
    # Caption previews are deliberately redacted even for SD.
    if any(len(r)>10 and r[10] not in ('',None) for r in ir): raise ValueError('Caption preview must be omitted')
    health=tabs.get('System_Health',[])[1:]
    if any(not r or r[0] not in ('meta_insights','autodm') for r in health): raise ValueError('Non-SD health record')
    last=next((r for r in health if r[0]=='meta_insights'),None)
    source_fresh=False
    if last and len(last)>2 and last[2]=='ok':
        try: source_fresh=0 <= now.timestamp()-float(last[1]) <= 48*3600
        except (ValueError,TypeError): pass
    fetched=datetime.fromisoformat(a['fetched_at'].replace('Z','+00:00'))
    if fetched.tzinfo is None: raise ValueError('Analytics timestamp must have timezone')
    snapshot_fresh=0 <= (now-fetched).total_seconds() <= CONFIG['max_snapshot_age_hours']*3600
    return {'status':'available' if source_fresh and snapshot_fresh else 'stale_or_unverified','media_rows':sum(r[2] in ('VIDEO','REELS','CAROUSEL_ALBUM','IMAGE') for r in ir),'source_fresh':source_fresh,'snapshot_fresh':snapshot_fresh,'limitations':['Auto_DM and Daily_Metrics aggregate unless independently attributed; never use as SD Reel conversion. VIDEO does not establish Trial status. Missing metrics unknown; no retention curve or watch time inferred.']}

def fetch(client=None, require_analytics=False, *, api=None):
    from sd_sheets_access import connect
    from validate_learning import fetch_account_analytics
    if client is not None:
        raise ValueError('Use sd_sheets_access.py --enroll-desktop for encrypted read-only enrollment')
    if api is None:
        api=connect()
    sid=CONFIG['spreadsheet_id']; meta=api.get(spreadsheetId=sid,fields='sheets(properties(title,gridProperties(rowCount,columnCount)))').execute()
    sizes={s['properties']['title']:s['properties']['gridProperties'] for s in meta['sheets']}
    # Read brand identity before larger reads.
    check=api.values().get(spreadsheetId=sid,range="'Master Dashboard'!B2").execute().get('values',[])
    if check!=[['SD']]: raise ValueError('Brand ID mismatch')
    tabs={}
    for name,header in CONFIG['headers'].items():
        if name not in sizes: raise ValueError('Missing tab '+name)
        end=min(sizes[name]['rowCount'],15) if name=='Master Dashboard' else sizes[name]['rowCount']
        rows=[]; width=len(header)
        # Bound each read; retain blank positions across pages.
        for start in range(1,end+1,500):
            stop=min(start+499,end)
            vals=api.values().get(spreadsheetId=sid,range=f"'{name}'!A{start}:{column(width)}{stop}",valueRenderOption='UNFORMATTED_VALUE').execute().get('values',[])
            rows.extend(vals+[[]]*(stop-start+1-len(vals)))
        while rows and not rows[-1]: rows.pop()
        tabs[name]=rows
    doc={'spreadsheet_id':sid,'fetched_at':datetime.now(timezone.utc).isoformat(),'tabs':tabs}
    try: doc['learning_analytics']=fetch_account_analytics(api)
    except Exception as error:
        if require_analytics:
            raise ValueError(f'Exact-account production analytics read failed: {type(error).__name__}') from None
        doc['learning_analytics_unavailable']=True
    return doc

def main():
    p=argparse.ArgumentParser(description='SD-only read/validate; no sheet writes');g=p.add_mutually_exclusive_group(required=True);g.add_argument('--oauth-client');g.add_argument('--existing-oauth',action='store_true');g.add_argument('--input');g.add_argument('--local-cache',action='store_true');p.add_argument('--output');p.add_argument('--refresh-local',action='store_true');p.add_argument('--require-ready',nargs='?',const='__ANY__',help='Fail closed unless snapshot/report/analytics are fresh and Ready ideas exist (or match IDEA_ID)');args=p.parse_args()
    if args.refresh_local and (not args.existing_oauth or args.output):
        p.error('--refresh-local requires --existing-oauth and uses the private local path')
    try:
        if args.input or args.local_cache:
            doc=json.loads((LOCAL_CACHE if args.local_cache else Path(args.input)).read_text(encoding='utf-8'))
        else:
            doc=fetch(args.oauth_client, require_analytics=args.existing_oauth)
        result=validate(doc)
        if args.refresh_local:
            if not (result['snapshot_fresh'] and result['report_fresh'] and result['analytics']['source_fresh']):
                raise ValueError('Live evidence is stale; preserved the previous local snapshot')
            save_snapshot(doc, LOCAL_CACHE)
            result['private_cache_refreshed']=True
        if args.output:
            save_snapshot(doc, Path(args.output))
        if args.require_ready is not None:
            if not (result['snapshot_fresh'] and result['report_fresh'] and result['analytics'].get('source_fresh')):
                raise ValueError('Pre-production gate failed: snapshot, report, or analytics source is stale')
            if not result['ready_ids']:
                raise ValueError('Pre-production gate failed: Ready ideas count is 0')
            if args.require_ready != '__ANY__' and args.require_ready not in result['ready_ids']:
                raise ValueError(f"Pre-production gate failed: {args.require_ready} is not Ready in live sheet")
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except Exception as e:
        print('SD CHECK FAILED: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
