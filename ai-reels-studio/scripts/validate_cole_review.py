"""Read-only EP002 technical regression gate. Run from the project root."""
import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.audio.sound_events import codegeex_events, remap_events
from src.distribution.qa import blockers
from src.overhaul.editorial.qa import validate
from src.qa.pauses import mapped, retime, words
from src.qa.regression import validate_captions

EP = ROOT / 'episodes/ep004-open-ai-tools'
SOUND = EP / 'sound-review-v3'
FROZEN = EP / 'sound-final-review-1'
CLOCK = EP / 'quality-review-v3'
SOURCE = EP / 'exact-transcript-review'
PROOF = EP / 'cole-review'
FIRST, COUNT = 825, 302
W, H = 540, 960
REPORT_SCOPE = 'Private CodeGeeX repair. Spoken-word preservation is relative to the frozen A audio.'


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(value, description):
    if not value:
        raise ValueError(description)


def test_suite():
    result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                            cwd=ROOT, capture_output=True, text=True)
    require(result.returncode == 0, result.stderr)
    return result.stderr.strip().splitlines()


def protected_inputs():
    pinned = {
        FROZEN/'C.mp4': '7c8b8b926cb77b2b1ab8c37663ce6c216c5b15bc366fe3bc7a28521f8b6d4745',
        FROZEN/'Checks.json': '3e13c5de2d04f34e4fd192c54b2eaa3bbd51bebcb392bbc11c2032cc06c778f2',
        EP/'codegeex_illustration.py': '883f101f7ba74dab0196d5ce4fa4d1fac31f5c860dc626785be90c36fe6f41b7',
        SOURCE/'script-exact.txt': '275f7f9f197327584d408a143182ca1bc6a7e6f28f3e2ccefb8c57e2b13766ea',
        ROOT/'config/shyam_brand.v1.json': '80821790a8e0da915d2bd9bfe1aeaa0d6fe80af5d86696ef7284b013b94684dc',
        ROOT/'config/voice.json': '214da7cc67d6d3da22b4cc2d853952ad49944b96c130aaaa7048aa25add49f8b',
        EP/'publication.json': 'b51513b032260bd7db35c52a74a3b350cbe315447d2c084ff1c8f5e83dfda41d',
    }
    for path, expected in pinned.items():
        require(digest(path) == expected, f'Frozen input changed: {path}')
    inventory = load(FROZEN/'Checks.json')['protected_source_hashes']
    for old, expected in inventory.items():
        # The freeze inventory was originally recorded with Windows absolute paths.
        path = ROOT / old.replace('\\','/').split('/ai-reels-studio/',1)[1]
        require(digest(path) == expected, f'Baseline evidence changed: {path}')
    return {'pins': len(pinned), 'original_inventory_entries': len(inventory)}


def chronology():
    provider = load(next(SOURCE.glob('narration/*/timing.json')))
    voice = load(ROOT/'config/voice.json')
    for key in ('voice_id', 'model_id', 'voice_settings'):
        require(provider['request'][key] == voice[key], f'Provider differs from approved {key}')
    transcript = (SOURCE/'script-exact.txt').read_text(encoding='utf-8-sig').split()
    require(''.join(provider['alignment']['characters']).split() == transcript, 'Spoken alignment sequence mismatch')
    cuts = [g['removed_frames'] for g in load(CLOCK/'edit-decisions.json')['gaps'] if g['removed_frames']]
    new = retime(provider['alignment'], cuts, 30)
    require(new == load(CLOCK/'edited-alignment.json'), 'Edited character timing drift')
    captions = load(CLOCK/'caption-cues.json')
    validate_captions(captions, mapped(1760,cuts))
    for cue in captions:
        require(cue['output_frames'] == [mapped(f,cuts) for f in cue['source_frames']], 'Caption drift')
    source = {cue['lines'][0]:cue['source_frames'][0] for cue in captions}
    events = codegeex_events('EP002',source['Translate code from one'],source['Use it with VS Code, too.'])
    events = remap_events(events, load(CLOCK/'edit-decisions.json')['spans'])
    evidence = load(FROZEN/'Checks.json')['events']
    require([(e.event_id,e.global_frame,e.global_frame-FIRST) for e in events] ==
            [(e['id'],e['global_frame'],e['local_frame']) for e in evidence], 'Sound events drifted from picture')
    rights = load(SOUND/'license-manifest.json')
    library = ROOT/'assets/sound/keyboard-v1'
    require(rights == load(library/'manifest.json'), 'Rights inventories differ')
    for asset in rights:
        require(asset['license']=='CC0-1.0' and asset['commercial'] and asset['creator'] and
                asset['source'].startswith('https://') and digest(library/asset['file'])==asset['sha256'],
                'Incomplete rights or wrong sound source')
    return {'aligned_words':len(words(new)), 'caption_cues':len(captions), 'original_sound_assets':len(rights),
            'original_sfx_local_frames':[e.global_frame-FIRST for e in events]}


def publication():
    brief = load(EP/'publication.json')
    reasons = blockers(brief,{})
    require(brief['video_status']=='review-only' and brief['publication_date'] is None and not brief['approvals'],
            'Unexpected distribution permission or scheduled date')
    require(any('Claim needs verification' in reason for reason in reasons), 'Missing factual blocker')
    return {'status':'BLOCKED', 'reasons':reasons, 'allowed_operations':['local private review']}


def audio_hash(path):
    result = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','pcm_f32le',
                                      '-f','hash','-hash','sha256','-'])
    return result.decode().strip()


def media(candidate):
    baseline = SOUND/'A.mp4'
    for path in (baseline,candidate):
        validate(path,COUNT,(W,H),True)
    fingerprint = audio_hash(baseline)
    require(audio_hash(candidate)==fingerprint, 'Decoded narration differs or has added/missing samples')
    return {'decoded_frames':COUNT,'fps':30,'decoded_pcm':fingerprint,'source':str(baseline.relative_to(ROOT))}


def region_regression(candidate):
    # Compare all three native decoded YUV420 planes. Avoid RGB conversion bleeding across a mask.
    size = W*H*3//2
    change_count = 0
    sequence = hashlib.sha256()
    with ExitStack() as stack:
        pipes = [stack.enter_context(subprocess.Popen(
            ['ffmpeg','-v','error','-i',str(path),'-map','0:v:0','-pix_fmt','yuv420p','-f','rawvideo','-'],
            stdout=subprocess.PIPE)) for path in [SOUND/'A.mp4',candidate]]
        # On early rejection shut down all pipe writers before their context managers wait.
        for pipe in pipes:
            stack.callback(pipe.kill)
        for frame in range(COUNT):
            old,new = [p.stdout.read(size) for p in pipes]
            require(len(old)==len(new)==size, f'Incomplete frame {frame}')
            sequence.update(new)
            if old==new:
                continue
            require(frame < 211, f'Unexpected post-result change at {frame}')
            change_count += 1
            offset=0
            for scale in (1,2,2):
                height,width = H//scale,W//scale
                shape=(height,width)
                p,q=[np.frombuffer(raw,np.uint8,width*height,offset).reshape(shape) for raw in (old,new)]
                rows,cols=np.nonzero(p!=q)
                if rows.size:
                    require(rows.min()>=360//scale and rows.max()<676//scale and cols.min()>=36//scale
                            and cols.max()<504//scale,f'Unexpected change outside demonstration at {frame}')
                offset+=width*height
        for pipe in pipes:
            require(not pipe.stdout.read() and pipe.wait()==0,'Extra frames or decoder failure')
    require(change_count>0,'Identical candidate does not repair the demonstration')
    require(sequence.hexdigest() == '8e6543ebc8e9a3cb24c9575d8d995fca17c800b1c96fe13d36190be7b1efbecd',
            'Decoded pixels differ from the independently inspected CodeGeeX repair reference')
    return {'changed_frames':change_count,'yuv_sha256':sequence.hexdigest(),
            'exact_unchanged':'captions, headlines, outside demonstration, frames 211 through 301'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',type=Path,default=PROOF/'After.mp4')
    parser.add_argument('--report',type=Path,default=PROOF/'validation.json')
    args=parser.parse_args()
    report_path = args.report.resolve()
    if report_path.suffix.lower() != '.json' or report_path == args.candidate.resolve():
        parser.error('Use a separate JSON report file')
    if report_path.exists():
        try:
            previous = load(report_path)
        except (ValueError, OSError):
            previous = {}
        if report_path != (PROOF/'validation.json').resolve() or previous.get('scope') != REPORT_SCOPE:
            parser.error('Refusing to replace another artifact or input')
    checks={}
    for name,check in [('unit_tests',test_suite),('frozen_sources',protected_inputs),('alignment_rights_voice',chronology),
                       ('distribution_gate',publication),('media_decode_and_voice',lambda:media(args.candidate)),
                       ('frame_and_caption_regression',lambda:region_regression(args.candidate))]:
        try:
            checks[name]={'status':'PASS','evidence':check()}
        except Exception as ex:
            checks[name]={'status':'FAIL','reason':str(ex)}
    good=all(c['status']=='PASS' for c in checks.values())
    report={'candidate':str(args.candidate),'technical_status':'PASS' if good else 'FAIL','checks':checks,
            'publication':'BLOCKED','artistic_approval':'CREATIVE_REVIEW_REQUIRED',
            'listening':'NOT VERIFIED','scope':REPORT_SCOPE}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    for name,v in checks.items():
        print(name,v['status'],v.get('reason',''))
    return 0 if good else 1


if __name__=='__main__':
    sys.exit(main())
