#!/usr/bin/env python3
"""Offline, fail-closed reel QA. Python 3.10+, NumPy, FFmpeg/ffprobe on PATH."""
import argparse, hashlib, json, math, re, subprocess, sys, unicodedata
from pathlib import Path
from fractions import Fraction
import numpy as np
ROOT=Path(__file__).resolve().parent

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def load(p):
    def reject_constant(s): raise ValueError('Nonfinite JSON constant: '+s)
    def unique(pairs):
        out={}
        for k,v in pairs:
            if k in out: raise ValueError('Duplicate JSON key: '+k)
            out[k]=v
        return out
    return json.loads(Path(p).read_text(encoding='utf-8-sig'),parse_constant=reject_constant,object_pairs_hook=unique)

def is_hash(s): return isinstance(s,str) and re.fullmatch(r'[a-f0-9]{64}',s) is not None
TECH_CHECKS=('dimensions','frame_rate','duration','encoding','audio_present','av_drift','video_decode','black_frames','audio_decode','loudness','true_peak','caption_readability')
def finite_num(x): return type(x) in (int,float) and math.isfinite(x)
def expected_checks(policy):
    ids=list(TECH_CHECKS)+policy['review_checks']
    if len(set(ids))!=len(ids): raise ValueError('Duplicate policy checks')
    return set(ids)

def save(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def cmd(args): return subprocess.run(args,capture_output=True,check=True)
def ffprobe(p): return json.loads(cmd(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]).stdout)
def check(name,status,detail): return {'id':name,'status':status,'detail':detail}
def flag(name,ok,detail): return check(name,'PASS' if ok else 'FAIL',detail)
def verdict(checks): return 'FAIL' if any(c['status']=='FAIL' for c in checks) else 'BLOCKED' if any(c['status']=='UNKNOWN' for c in checks) else 'PASS'
def clock(s):
    h,m,sec,ms=map(int,re.split('[:,.]',s))
    if m>=60 or sec>=60: raise ValueError('Invalid SRT clock range')
    return h*3600+m*60+sec+ms/1000

def parse_srt(path):
    raw=Path(path).read_text(encoding='utf-8-sig').strip();cues=[]
    for block in re.split(r'\n\s*\n',raw):
        lines=block.splitlines(); idx=next((i for i,l in enumerate(lines) if '-->' in l),-1)
        if idx<0: raise ValueError('Invalid SRT block: '+block[:80])
        m=re.fullmatch(r'\s*(\d\d:\d\d:\d\d[,\.]\d{3})\s*-->\s*(\d\d:\d\d:\d\d[,\.]\d{3})\s*',lines[idx]);
        if not m: raise ValueError('Invalid SRT timestamp')
        text=[re.sub(r'<[^>]+>','',x).strip() for x in lines[idx+1:]]
        cues.append({'start':clock(m[1]),'end':clock(m[2]),'lines':text})
    if not cues: raise ValueError('No caption cues')
    return cues

def chars(s):
    # Count visible base characters and spaces; combining marks are excluded, not a full grapheme segmenter.
    return sum(not unicodedata.category(c).startswith('M') and unicodedata.category(c)!='Cf' for c in unicodedata.normalize('NFC',s))

def captions(path,duration,p):
    if not path: return [check('caption_readability','UNKNOWN','Provide exact rendered captions as SRT; ASR transcript alone is not rendered captions.')],{}
    try: cues=parse_srt(path)
    except Exception as e: return [check('caption_readability','FAIL',str(e))],{}
    violations=[];stats=[];prev=0
    for i,c in enumerate(cues,1):
        a,b,lines=c['start'],c['end'],c['lines'];d=b-a;n=chars(' '.join(lines));cps=n/d if d>0 else None;bad=[]
        if a<0 or b>duration+p['end_tolerance_seconds'] or a<prev-0.001 or d<=0: bad.append('invalid_or_overlapping_time')
        if d<p['min_duration_seconds']: bad.append('short_display')
        if not n: bad.append('empty_text')
        if cps is None or cps>p['max_cps']: bad.append('reading_speed')
        if len(lines)>p['max_lines'] or any(chars(l)>p['max_line_chars'] for l in lines): bad.append('line_length')
        if bad: violations.append({'cue':i,'reasons':bad})
        stats.append({'cue':i,'start':a,'end':b,'cps':round(cps,3) if cps is not None else None,'text':'\n'.join(lines)})
        prev=b
    return [flag('caption_readability',not violations,violations or 'All SRT cues meet policy')],{'cue_count':len(cues),'max_cps':max((c['cps'] for c in stats if c['cps'] is not None),default=0),'violation_count':len(violations),'cues':stats}

def media(path,p):
    info=ffprobe(path);v=next((s for s in info['streams'] if s['codec_type']=='video'),None);a=next((s for s in info['streams'] if s['codec_type']=='audio'),None)
    if not v: raise ValueError('No video stream')
    if sum(x['codec_type']=='video' for x in info['streams'])!=1 or sum(x['codec_type']=='audio' for x in info['streams'])>1: raise ValueError('Ambiguous multiple video/audio streams; select and export a single intended track')
    duration=float(info['format']['duration']);fps=float(Fraction(v['avg_frame_rate']));vp=p['video'];mp=p['motion'];ap=p['audio']
    checks=[flag('dimensions',(v['width'],v['height'])==(vp['width'],vp['height']),[v['width'],v['height']]),flag('frame_rate',abs(fps-vp['fps'])<=vp['fps_tolerance'],fps),flag('duration',vp['min_duration']<=duration<=vp['max_duration'],duration),flag('encoding',v['codec_name']==vp['codec'] and v.get('pix_fmt')==vp['pixel_format'],[v['codec_name'],v.get('pix_fmt')]),flag('audio_present',a is not None,'Audio stream' if a else 'Missing audio')]
    vd=float(v.get('duration',duration));ad=float(a.get('duration',duration)) if a else None
    # Duration alone misses offset tracks: test both endpoints and declared container span.
    if a and all(k in v and k in a for k in ('duration','start_time')):
        vs,ats=float(v['start_time']),float(a['start_time']);delta=max(abs(vs-ats),abs(vs+vd-ats-ad))
        checks.append(flag('av_drift',delta<=vp['max_av_drift_seconds'],{'start_delta':abs(vs-ats),'end_delta':abs(vs+vd-ats-ad),'max_delta':delta}))
    else: checks.append(check('av_drift','UNKNOWN','Stream duration/start unavailable'))
    # Decode every frame and downscale for analysis, preserving frame count. Motion is sampled, not a release score.
    W,H=180,320;size=W*H;step=max(1,round(fps*mp['sample_seconds']));n=0;black=[];changes=[];prev=None;run=0;holds=[]
    import tempfile
    with tempfile.TemporaryFile() as err:
        proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-vf',f'scale={W}:{H},format=gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=err)
        while True:
            b=proc.stdout.read(size)
            if not b:break
            if len(b)!=size: break
            x=np.frombuffer(b,np.uint8)
            if x.mean()<=mp['black_mean_max'] and np.mean(x>25)<=mp['black_bright_pixel_fraction_max']: black.append(n)
            if n%step==0:
                if prev is not None:
                    mad=float(np.abs(x.astype(np.int16)-prev).mean());changes.append(mad)
                    if mad<mp['low_change_mad']: run+=1
                    else:
                        if run*step/fps>=mp['review_hold_seconds']: holds.append([round((n-(run+1)*step)/fps,2),round((n-step)/fps,2)])
                        run=0
                prev=x.astype(np.int16)
            n+=1
        proc.stdout.close();rc=proc.wait();err.seek(0);error=err.read().decode(errors='replace')
    if run*step/fps>=mp['review_hold_seconds']:holds.append([round((n-1)//step*step/fps-run*step/fps,2),round((n-1)//step*step/fps,2)])
    expected=int(v['nb_frames']) if str(v.get('nb_frames','')).isdigit() else None
    checks.append(flag('video_decode',rc==0 and n>0 and (expected is None or n==expected),{'decoded':n,'container_frames':expected,'error':error[:1000]}))
    checks.append(flag('black_frames',not black,{'count':len(black),'first_indices':black[:30]}))
    audio={}
    if a:
        r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','info','-xerror','-i',str(path),'-map','0:a:0','-af','loudnorm=I=-15:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True)
        chunks=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',r.stderr,re.S)
        try:
            q=json.loads(chunks[-1]);lufs=float(q['input_i']);peak=float(q['input_tp']);assert math.isfinite(lufs) and math.isfinite(peak)
            audio={'lufs':lufs,'true_peak_dbtp':peak}; checks.extend([flag('audio_decode',r.returncode==0,'FFmpeg loudness pass'),flag('loudness',ap['min_lufs']<=lufs<=ap['max_lufs'],lufs),flag('true_peak',peak<=ap['max_true_peak_dbtp']+ap['peak_tolerance_db'],peak)])
        except Exception: checks.extend([flag('audio_decode',r.returncode==0,'FFmpeg'),check('loudness','UNKNOWN','Could not measure finite audio loudness'),check('true_peak','UNKNOWN','Could not measure finite true peak')])
        try: audio['stream_hash']=cmd(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).stdout.decode().strip()
        except Exception: audio['stream_hash']=None
    else: checks.extend(check(x,'UNKNOWN','No audio') for x in ['audio_decode','loudness','true_peak'])
    metrics={'duration':duration,'fps':fps,'decoded_frames':n,'black_frames':len(black),'audio':audio,'motion':{'sample_interval':step/fps,'sample_intervals':len(changes),'low_change_fraction':sum(x<mp['low_change_mad'] for x in changes)/len(changes) if changes else None,'major_changes':sum(x>mp['major_change_mad'] for x in changes),'review_holds':holds,'note':'Pixel differences are diagnostic only. Intentional holds and meaningful motion need review.'}}
    return checks,metrics

def reviews(path,video_hash,policy):
    data=load(path) if path else {};base=Path(path).resolve().parent if path else ROOT;rows=data.get('checks',{});out=[]
    for k in policy['review_checks']:
        r=rows.get(k,{});status=r.get('status','UNKNOWN');detail=r.get('notes','No review supplied')
        if data.get('video_sha256')!=video_hash: status='UNKNOWN';detail='Review missing or bound to a different export'
        elif status=='PASS':
            # This is a reviewer attestation, not machine proof. Require local evidence, hash and notes.
            artifacts=r.get('artifacts',[]);valid=bool(isinstance(r.get('reviewer'),str) and r['reviewer'].strip() and isinstance(r.get('notes'),str) and r['notes'].strip() and isinstance(r.get('timecodes'),list) and r['timecodes'] and isinstance(artifacts,list) and artifacts)
            for x in artifacts:
                try:
                    f=(base/x['path']).resolve();valid=valid and f.is_file() and f.stat().st_size>0 and is_hash(x['sha256']) and sha(f)==x['sha256']
                except Exception:valid=False
            if not valid: status='UNKNOWN';detail='PASS needs reviewer, notes, timecodes and matching evidence artifact hashes'
        if status not in ('PASS','FAIL','UNKNOWN'):status='UNKNOWN'
        out.append(check(k,status,detail))
    return out

def build_report(video,episode,caption_file,review_file,policy_path):
    p=load(policy_path);video=Path(video);h=sha(video);ph=sha(policy_path)
    ch=sha(caption_file) if caption_file else None;rh=sha(review_file) if review_file else None
    checks,m=media(video,p);cc,cm=captions(caption_file,m['duration'],p['captions']);checks+=cc;checks+=reviews(review_file,h,p)
    if h!=sha(video) or ph!=sha(policy_path) or ch!=(sha(caption_file) if caption_file else None) or rh!=(sha(review_file) if review_file else None): raise ValueError('Input changed during audit')
    report={'schema':'reelqa/2','episode':episode,'video':video.name,'video_sha256':h,'policy_sha256':ph,'policy_version':p['version'],'engine_sha256':sha(Path(__file__)),'caption_sha256':ch,'review_sha256':rh,'checks':checks,'metrics':{**m,'captions':cm},'release':verdict(checks),'audience_validation':'UNTESTED','review_note':'PASS review entries are human/agent attestations with evidence, not independent proof.'}
    validate_report(report,p,ph);return report

def audit(args):
    report=build_report(args.video,args.episode,args.captions,args.review,args.policy)
    save(args.out,report);print(f"{report['release']}: {args.out}");return 0 if report['release']=='PASS' else 2

def validate_report(r,p,ph):
    if r.get('schema')!='reelqa/2' or r.get('policy_sha256')!=ph or r.get('policy_version')!=p['version'] or r.get('engine_sha256')!=sha(Path(__file__)): raise ValueError('Report not produced for current schema, policy and engine; re-audit')
    if not isinstance(r.get('episode'),str) or not r['episode'].strip() or not is_hash(r.get('video_sha256')): raise ValueError('Invalid episode or video hash')
    for key in ('caption_sha256','review_sha256'):
        if key not in r or (r[key] is not None and not is_hash(r[key])): raise ValueError('Invalid input hash '+key)
    ids=[x['id'] for x in r['checks']]
    if set(ids)!=expected_checks(p) or len(ids)!=len(set(ids)): raise ValueError('Missing, extra or duplicate mandatory gates')
    states={x['id']:x['status'] for x in r['checks']}
    if any(x not in ('PASS','FAIL','UNKNOWN') for x in states.values()) or r['release']!=verdict(r['checks']): raise ValueError('Invalid report status')
    m=r['metrics']
    if any(not finite_num(m.get(k)) for k in ('duration','fps','decoded_frames','black_frames')) or m['duration']<=0 or m['fps']<=0 or type(m['decoded_frames']) is not int or m['decoded_frames']<0 or type(m['black_frames']) is not int or not 0<=m['black_frames']<=m['decoded_frames']:raise ValueError('Invalid core metrics')
    # Reject status/metric contradictions for objective gates.
    vp=p['video'];ap=p['audio'];cp=p['captions'];au=m.get('audio',{});cap=m.get('captions',{})
    consistent={'duration':vp['min_duration']<=m['duration']<=vp['max_duration'],'frame_rate':abs(m['fps']-vp['fps'])<=vp['fps_tolerance'],'black_frames':m['black_frames']==0}
    if states['video_decode']=='PASS' and m['decoded_frames']<=0:raise ValueError('PASS with no decoded frames')
    for k,field,fn in [('loudness','lufs',lambda v:ap['min_lufs']<=v<=ap['max_lufs']),('true_peak','true_peak_dbtp',lambda v:v<=ap['max_true_peak_dbtp']+ap['peak_tolerance_db'])]:
        if finite_num(au.get(field)):consistent[k]=fn(au[field])
        elif states[k]=='PASS':raise ValueError('PASS missing '+field)
    if states['caption_readability']=='PASS':
        if not r['caption_sha256'] or type(cap.get('cue_count')) is not int or cap['cue_count']<=0 or cap.get('violation_count')!=0 or not finite_num(cap.get('max_cps')) or not 0<cap['max_cps']<=cp['max_cps']:raise ValueError('PASS missing or contradictory caption data')
    if any(states[k]=='PASS' for k in p['review_checks']) and not r['review_sha256']:raise ValueError('PASS review missing input hash')
    for k,ok in consistent.items():
        if states[k]!=('PASS' if ok else 'FAIL'):raise ValueError('Metric contradicts gate: '+k)
    if r.get('audience_validation')!='UNTESTED':raise ValueError('Media report must not claim audience validation')

def compare_reports(b,c,preserve_audio=False,policy_path=ROOT/'policy.json'):
    p=load(policy_path);ph=sha(policy_path)
    for r in (b,c): validate_report(r,p,ph)
    if b['episode']!=c['episode']: raise ValueError('Incomparable episode')
    bm={x['id']:x for x in b['checks']};cm={x['id']:x for x in c['checks']}
    rows=[]
    for k in bm:
        x,y=bm[k]['status'],cm[k]['status'];change=({('FAIL','PASS'):'resolved',('UNKNOWN','PASS'):'newly_verified',('UNKNOWN','FAIL'):'newly_detected_failure',('PASS','FAIL'):'regressed',('PASS','UNKNOWN'):'regressed',('FAIL','UNKNOWN'):'unverified_repair'}.get((x,y),'unchanged'));rows.append({'id':k,'baseline':x,'candidate':y,'change':change})
    same_video=b['video_sha256']==c['video_sha256']
    if same_video:
        for r in rows:
            if r['change']=='resolved':r['change']='newly_verified'
    regression=[r['id'] for r in rows if r['change']=='regressed'];improved=[r['id'] for r in rows if r['change']=='resolved'];verified=[r['id'] for r in rows if r['change']=='newly_verified'];newfails=[r['id'] for r in rows if r['change']=='newly_detected_failure'];
    ah=b['metrics'].get('audio',{}).get('stream_hash');bh=c['metrics'].get('audio',{}).get('stream_hash');audio_equal=bool(ah and bh and ah==bh)
    if preserve_audio and not audio_equal:regression.append('required_audio_stream_hash')
    def at(o,path):
        for k in path.split('.'):o=o.get(k,{}) if isinstance(o,dict) else None
        return o if isinstance(o,(int,float)) else None
    metricrows=[]
    for path in ['duration','decoded_frames','black_frames','audio.lufs','audio.true_peak_dbtp','captions.max_cps','captions.violation_count','motion.low_change_fraction','motion.major_changes']:
        x,y=at(b['metrics'],path),at(c['metrics'],path);metricrows.append({'metric':path,'baseline':x,'candidate':y,'delta':round(y-x,5) if x is not None and y is not None else None})
    return {'episode':b['episode'],'same_video':same_video,'baseline_sha256':b['video_sha256'],'candidate_sha256':c['video_sha256'],'release':c['release'],'regressions':regression,'resolved_checks':improved,'newly_verified_checks':verified,'newly_detected_failures':newfails,'checks':rows,'metrics':metricrows,'audio_hash_equal':audio_equal,'decision':'REJECT_REGRESSION' if regression else 'REJECT_FAILED_GATE' if c['release']=='FAIL' else 'ACCEPT' if c['release']=='PASS' and improved else 'PASS_NO_PROVEN_IMPROVEMENT' if c['release']=='PASS' else 'PARTIAL_IMPROVEMENT_NOT_RELEASED' if improved else 'PARTIAL_VERIFICATION_NOT_RELEASED' if verified else 'NO_PROVEN_IMPROVEMENT','note':'Report comparison is not tamper-proof; use release command to re-audit current files and pin baseline/policy. Unknown is not a pass. Newly verified means coverage improved, not necessarily the video. Motion deltas and duration are not engagement scores. Audience efficacy separate.'}

def compare(args):
    r=compare_reports(load(args.baseline),load(args.candidate),args.preserve_audio,args.policy);save(args.out,r);print(r['decision']);return 0 if r['decision']=='ACCEPT' else 2

def release(args):
    # Fresh audits, no trust in cached report statuses. Pin expected digests outside the repair agent.
    spec=load(args.manifest);base=Path(args.manifest).resolve().parent
    if not is_hash(args.expected_policy_sha256) or sha(args.policy)!=args.expected_policy_sha256:raise ValueError('Pinned policy digest mismatch')
    if not is_hash(args.expected_baseline_sha256) or not is_hash(args.expected_baseline_report_sha256):raise ValueError('Invalid pinned baseline digest')
    if sha(Path(__file__))!=args.expected_engine_sha256:raise ValueError('Pinned engine digest mismatch')
    def path(v):return (base/v).resolve() if v else None
    b=spec['baseline'];c=spec['candidate'];bv=path(b['video']);cv=path(c['video']);rp=path(b['report'])
    if sha(rp)!=args.expected_baseline_report_sha256:raise ValueError('Pinned baseline report changed')
    frozen=load(rp);validate_report(frozen,load(args.policy),args.expected_policy_sha256)
    if bv==cv or sha(bv)!=args.expected_baseline_sha256:raise ValueError('Baseline file changed or candidate overwrites baseline')
    br=build_report(bv,spec['episode'],path(b.get('captions')),path(b.get('review')),args.policy)
    if br!=frozen:raise ValueError('Fresh baseline differs from frozen baseline report; investigate changed inputs or environment')
    cr=build_report(cv,spec['episode'],path(c.get('captions')),path(c.get('review')),args.policy)
    if br['video_sha256']!=args.expected_baseline_sha256 or sha(bv)!=args.expected_baseline_sha256 or sha(cv)!=cr['video_sha256'] or sha(args.policy)!=args.expected_policy_sha256 or sha(rp)!=args.expected_baseline_report_sha256 or sha(Path(__file__))!=args.expected_engine_sha256:raise ValueError('Pinned input changed during release verification')
    r=compare_reports(br,cr,args.preserve_audio,args.policy);r['verification']='FRESH_FILE_AUDIT';r['baseline_report']=br;r['candidate_report']=cr
    save(args.out,r);print(r['decision']);return 0 if r['decision']=='ACCEPT' else 2

def plan(args):
    r=load(args.report);actions=[{'check':c['id'],'status':c['status'],'observed':c['detail'],'action':FIXES.get(c['id'],'Investigate source; correct and rerender; rerun benchmark.')} for c in r['checks'] if c['status']!='PASS'];save(args.out,{'episode':r['episode'],'release':r['release'],'actions':actions});return 0
FIXES={'caption_readability':'Shorten or split cues at speech boundaries; retain meaning; distinguish summary from verbatim.','caption_alignment':'Transcribe actual final audio; validate word/phrase timing by listening; record timing evidence.','caption_render_match':'Compare rendered overlay with SRT and final audio, including first and last cue.','claim_evidence':'Map every factual claim to actual logs/screens/records; qualify or remove unsupported claims.','real_execution':'Capture authorized genuine UI interaction; label diagrams/mockups.','narration_complete':'Compare approved script, ASR and audible final phrase; re-record or trim at a complete thought.','mobile_layout':'Inspect actual encoded frames at phone size, platform overlays, crop edges, safe zones and glyphs.','motion_purpose':'Inspect flagged holds; add relevant reveals/actions, never motion merely to raise MAD.','cta_fulfillment':'Test keyword, eligible/ineligible follow gate and actual delivery using authorized test accounts.','audio_listening':'Listen for truncation, distortion, music masking and pronunciation.','privacy_rights':'Verify rights, redact identifiers/secrets and confirm authorized test accounts.','hook_proof':'Show a truthful tangible result early, then establish scope.','brand_consistency':'Use approved warm cream/red editorial hierarchy, no ghost type or avatar; inspect encoded frames.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('audit');a.add_argument('--video',required=True);a.add_argument('--episode',required=True);a.add_argument('--captions');a.add_argument('--review');a.add_argument('--policy',default=str(ROOT/'policy.json'));a.add_argument('--out',required=True);a.set_defaults(fn=audit)
    c=sub.add_parser('compare');c.add_argument('--baseline',required=True);c.add_argument('--candidate',required=True);c.add_argument('--preserve-audio',action='store_true');c.add_argument('--policy',default=str(ROOT/'policy.json'));c.add_argument('--out',required=True);c.set_defaults(fn=compare)
    rel=sub.add_parser('release');rel.add_argument('--manifest',required=True);rel.add_argument('--expected-policy-sha256',required=True);rel.add_argument('--expected-baseline-sha256',required=True);rel.add_argument('--expected-baseline-report-sha256',required=True);rel.add_argument('--expected-engine-sha256',required=True);rel.add_argument('--policy',default=str(ROOT/'policy.json'));rel.add_argument('--preserve-audio',action='store_true');rel.add_argument('--out',required=True);rel.set_defaults(fn=release)
    f=sub.add_parser('plan');f.add_argument('--report',required=True);f.add_argument('--out',required=True);f.set_defaults(fn=plan)
    args=parser.parse_args()
    try:return args.fn(args)
    except Exception as e:print('ERROR:',e,file=sys.stderr);return 3
if __name__=='__main__':sys.exit(main())
