import copy,subprocess,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import qa,audience
P=qa.load(qa.ROOT/'policy.json')
class Media(unittest.TestCase):
 def test_generated_media_controls(self):
  with tempfile.TemporaryDirectory() as t:
   p=copy.deepcopy(P);p['video'].update(width=160,height=90,fps=10,min_duration=1,max_duration=2)
   for color in ['white','black']:
    f=Path(t)/(color+'.mp4');subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=c={color}:size=160x90:rate=10:duration=1.2','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=1.2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(f)],check=True)
    checks,m=qa.media(f,p);states={x['id']:x['status'] for x in checks};self.assertEqual(m['decoded_frames'],12);self.assertEqual(states['video_decode'],'PASS');self.assertEqual(states['black_frames'],'FAIL' if color=='black' else 'PASS');self.assertEqual(states['loudness'],'FAIL')
   bad=Path(t)/'corrupt.mp4';bad.write_bytes(b'not mp4');self.assertRaises(subprocess.CalledProcessError,qa.media,bad,p)
 def test_av_offset(self):
  with tempfile.TemporaryDirectory() as t:
   p=copy.deepcopy(P);p['video'].update(width=160,height=90,fps=10,min_duration=1,max_duration=3)
   f=Path(t)/'delayed.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=c=white:size=160x90:rate=10:duration=1.2','-itsoffset','0.3','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=1.2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(f)],check=True)
   checks,m=qa.media(f,p);gate=next(x for x in checks if x['id']=='av_drift');self.assertEqual(gate['status'],'FAIL');self.assertGreater(gate['detail']['start_delta'],.12)
 def test_audience_missing(self):
  x=qa.load(qa.ROOT/'audience_template.json');self.assertEqual(audience.compare(x,x,P['audience'])['decision'],'INSUFFICIENT_DATA')
 def test_audience_synthetic(self):
  x=qa.load(qa.ROOT/'audience_template.json');x.update(duration_seconds=40,reach=1000,plays=1000,total_watch_seconds=15000,shares=20,saves=30,eligible_comments=20,confirmed_resource_dms=15,experiment_id='E',population_definition='cohort',metric_definition='defined',variant_id='A',media_id='postA',video_sha256='a'*64,source_sha256='c'*64);y=copy.deepcopy(x);y.update(total_watch_seconds=17000,variant_id='B',media_id='postB',video_sha256='b'*64,source_sha256='d'*64);self.assertEqual(audience.compare(x,y,P['audience'])['decision'],'DESCRIPTIVE_IMPROVEMENT');y['shares']=10;self.assertEqual(audience.compare(x,y,P['audience'])['decision'],'TRADEOFF_OR_NO_IMPROVEMENT');y['window_hours']=12;self.assertRaises(ValueError,audience.compare,x,y,P['audience'])
 def audience_pair(self):
  x=qa.load(qa.ROOT/'audience_template.json');x.update(duration_seconds=40,reach=1000,plays=1000,total_watch_seconds=15000,shares=20,saves=30,eligible_comments=20,confirmed_resource_dms=15,experiment_id='E',population_definition='cohort',metric_definition='defined',variant_id='A',media_id='postA',video_sha256='a'*64,source_sha256='c'*64);y=copy.deepcopy(x);y.update(total_watch_seconds=17000,variant_id='B',media_id='postB',video_sha256='b'*64,source_sha256='d'*64);return x,y
 def test_same_audience(self):
  x,y=self.audience_pair();y['media_id']=x['media_id'];self.assertRaises(ValueError,audience.compare,x,y,P['audience'])
 def test_same_video(self):
  x,y=self.audience_pair();y['video_sha256']=x['video_sha256'];self.assertRaises(ValueError,audience.compare,x,y,P['audience'])
 def test_impossible_dm(self):
  x,y=self.audience_pair();y['confirmed_resource_dms']=21;self.assertRaises(ValueError,audience.compare,x,y,P['audience'])
 def test_missing_provenance(self):
  x,y=self.audience_pair();y['source_sha256']=None;self.assertEqual(audience.compare(x,y,P['audience'])['decision'],'INSUFFICIENT_DATA')
 def test_bad_count(self):
  x,y=self.audience_pair();y['reach']=True;self.assertRaises(ValueError,audience.compare,x,y,P['audience'])
if __name__=='__main__':unittest.main()
