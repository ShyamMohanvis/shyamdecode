"""Shared local checkpoint ledger for cooperating SD agents. No renderer or network calls."""
import argparse, datetime as dt, hashlib, json, sqlite3, sys
from pathlib import Path
from sd_sync import validate, CONFIG, LOCAL_CACHE, fetch as fetch_live_snapshot, save_snapshot
from validate_learning import validate as validate_experiment
STAGES=('learning','script','scene_plan','render','qa')
AGENTS=('codex','antigravity')

def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()

class Ledger:
    def __init__(self, workspace):
        self.root=Path(workspace).resolve(strict=True)
        config=self.root/'.agents/skills/shyam-decode-research/brand.json'
        c=json.loads(config.read_text(encoding='utf-8'))
        if c.get('brand_id')!='SD' or c.get('spreadsheet_id')!=CONFIG['spreadsheet_id']: raise ValueError('SD workspace marker mismatch')
        state=self.root/'.sd-workflow';state.mkdir(exist_ok=True)
        if state.is_symlink() or state.resolve().parent!=self.root: raise ValueError('Unsafe state directory')
        db=state/'jobs.sqlite3'
        if db.is_symlink(): raise ValueError('Unsafe database path')
        self.db=sqlite3.connect(db,timeout=5,isolation_level=None)
        self.db.row_factory=sqlite3.Row
        self.db.execute('CREATE TABLE IF NOT EXISTS jobs (idea TEXT PRIMARY KEY, owner TEXT, status TEXT NOT NULL, stage INTEGER NOT NULL DEFAULT 0, approval TEXT NOT NULL, snapshot_sha TEXT NOT NULL, updated TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS checkpoints (idea TEXT, stage INTEGER, path TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(idea,stage))')
        self.db.execute('CREATE TABLE IF NOT EXISTS experiment_receipts (idea TEXT PRIMARY KEY, path TEXT NOT NULL, sha TEXT NOT NULL)')
    def get(self,idea):
        r=self.db.execute('SELECT * FROM jobs WHERE idea=?',(idea,)).fetchone()
        if not r: raise ValueError('Job not found')
        return dict(r)
    def verify(self,idea):
        for r in self.db.execute('SELECT * FROM checkpoints WHERE idea=?',(idea,)):
            p=self.artifact(r['path'])
            if digest(p)!=r['sha']: raise ValueError('Checkpoint changed: '+r['path'])
        receipt = self.db.execute('SELECT path,sha FROM experiment_receipts WHERE idea=?',(idea,)).fetchone()
        if receipt and digest(self.artifact(receipt['path'])) != receipt['sha']:
            raise ValueError('Experiment receipt changed: ' + receipt['path'])

    def artifact(self,path):
        p=(self.root/path).resolve(strict=True)
        if not p.is_relative_to(self.root) or not p.is_file() or not p.stat().st_size or p.is_relative_to(self.root/'.sd-workflow'): raise ValueError('Artifact must be a nonempty workspace file outside state directory')
        return p
    def apply(self,cmd,idea,agent=None,snapshot=None,approval=None,stage=None,path=None):
        if not isinstance(idea,str) or not idea.startswith('SD|') or not idea[3:].strip(): raise ValueError('Invalid SD idea ID')
        if cmd!='status' and agent not in AGENTS: raise ValueError('Invalid agent')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if cmd=='claim':
                if not approval or not approval.strip(): raise ValueError('Explicit job approval reference required')
                if self.db.execute("SELECT 1 FROM jobs WHERE status='active'").fetchone(): raise ValueError('Another local job is active; pause it first')
                if not snapshot: raise ValueError('Snapshot path is required for claim')
                raw=Path(snapshot).read_bytes();doc=json.loads(raw);result=validate(doc)
                if idea not in result['ready_ids']: raise ValueError('Idea not Ready in fresh verified snapshot')
                self.db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?)',(idea,agent,'active',0,approval,hashlib.sha256(raw).hexdigest(),now()))
            elif cmd=='recover':
                r=self.get(idea)
                if r['status']!='active' or not approval or not approval.strip(): raise ValueError('Recovery requires active job and explicit user confirmation old agent AND renderer stopped')
                self.verify(idea)
                self.db.execute("UPDATE jobs SET owner=?,status='paused',updated=? WHERE idea=?",(agent,now(),idea))
            elif cmd=='resume':
                r=self.get(idea)
                if r['status']!='paused': raise ValueError('Only paused jobs can resume')
                if self.db.execute("SELECT 1 FROM jobs WHERE status='active'").fetchone(): raise ValueError('Another local job is active')
                self.verify(idea)
                self.db.execute("UPDATE jobs SET owner=?,status='active',updated=? WHERE idea=?",(agent,now(),idea))
            elif cmd in ('pause','checkpoint'):
                r=self.get(idea)
                if r['status']!='active' or r['owner']!=agent: raise ValueError('Not current active owner')
                self.verify(idea)
                if cmd=='pause': self.db.execute("UPDATE jobs SET status='paused',updated=? WHERE idea=?",(now(),idea))
                else:
                    i=r['stage']
                    if i>=len(STAGES) or stage!=STAGES[i]: raise ValueError('Wrong next stage')
                    p=self.artifact(path)
                    if stage == 'learning':
                        receipt = self.artifact(p.with_name('EXPERIMENT_RECEIPT.json'))
                        if receipt == p:
                            raise ValueError('The learning report and experiment receipt must be separate files')
                        raw_receipt = receipt.read_bytes()
                        data = json.loads(raw_receipt.decode('utf-8-sig'))
                        if data.get('idea_id') != idea or validate_experiment(data)['state'] != 'planned':
                            raise ValueError('Learning requires a planned experiment for this idea')
                        self.db.execute('INSERT INTO experiment_receipts VALUES (?,?,?)',
                                        (idea,str(receipt.relative_to(self.root)),hashlib.sha256(raw_receipt).hexdigest()))
                    rel=str(p.relative_to(self.root))
                    if self.db.execute('SELECT 1 FROM checkpoints WHERE idea=? AND path=?',(idea,rel)).fetchone(): raise ValueError('Each stage needs a distinct immutable artifact')
                    self.db.execute('INSERT INTO checkpoints VALUES (?,?,?,?)',(idea,i,str(p.relative_to(self.root)),digest(p)))
                    self.db.execute('UPDATE jobs SET stage=?,status=?,updated=? WHERE idea=?',(i+1,'complete' if i+1==len(STAGES) else 'active',now(),idea))
            elif cmd=='status': self.verify(idea)
            else: raise ValueError('Unknown command')
            result=self.get(idea);result['next_stage']=STAGES[result['stage']] if result['stage']<len(STAGES) else None
            result['checkpoints']=[dict(r) for r in self.db.execute('SELECT * FROM checkpoints WHERE idea=? ORDER BY stage',(idea,))]
            self.db.execute('COMMIT');return result
        except Exception:
            self.db.execute('ROLLBACK');raise

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace',required=True);p.add_argument('command',choices=['claim','resume','pause','recover','checkpoint','status']);p.add_argument('--idea',required=True);p.add_argument('--agent',choices=AGENTS);p.add_argument('--snapshot');p.add_argument('--local-cache',action='store_true');p.add_argument('--refresh',action='store_true');p.add_argument('--approval');p.add_argument('--stage',choices=STAGES);p.add_argument('--artifact');a=p.parse_args()
    try:
        snapshot=a.snapshot
        if a.command=='claim' and (a.refresh or a.local_cache):
            if a.snapshot: raise ValueError('Pass only one of --snapshot, --local-cache, or --refresh')
            if a.refresh:
                doc=fetch_live_snapshot(require_analytics=True)
                res=validate(doc)
                if not (res['snapshot_fresh'] and res['report_fresh'] and res['analytics']['source_fresh']):
                    raise ValueError('Live evidence is stale; preserved previous local snapshot')
                save_snapshot(doc, LOCAL_CACHE)
            snapshot=str(LOCAL_CACHE)
        print(json.dumps(Ledger(a.workspace).apply(a.command,a.idea,a.agent,snapshot,a.approval,a.stage,a.artifact),indent=2));return 0
    except Exception as e: print('SD JOB BLOCKED: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
