"""Render mono effects on a CFR timeline, with a separate dry voice stem."""
import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np

RATE=48000
def decode(path):
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar',str(RATE),'-ac','1','-f','f32le','-'])
    return np.frombuffer(data,'<f4')

def effects(events, library, first, stop, fps, occupied=(), settings=None):
    assets={a['id']:a for a in json.loads((library/'manifest.json').read_text())}
    seen=set(occupied)
    stem=np.zeros(round((stop-first)*RATE/fps),np.float32)
    for event in events:
        if not event.requires_sound:
            continue
        key=(event.global_frame,event.object_id,event.event_type)
        if event.event_id in seen or key in seen:
            raise ValueError('Duplicate or pre-existing sound')
        seen.update((key,event.event_id))
        asset=assets[event.category]
        path=(library/asset['file']).resolve()
        if not path.is_relative_to(library.resolve()) or asset['license']!='CC0-1.0' or hashlib.sha256(path.read_bytes()).hexdigest()!=asset['sha256']:
            raise ValueError('Unverified asset')
        config=(settings or {}).get(event.event_id,{})
        raw=decode(path)
        active=np.flatnonzero(abs(raw)>max(abs(raw))*.035)
        start=max(0,active[0]-48) if 'trim_start' not in config else round(config['trim_start']*RATE)
        pitch=2**(config.get('semitones',0)/12)
        indices=start+np.arange(round(RATE*event.duration_seconds))*pitch
        clip=np.interp(indices,np.arange(len(raw)),raw,left=0,right=0)
        clip*=10**(config.get('peak_db',-28)/20)/max(abs(clip))
        for reverse,duration in [(False,config.get('fade_in',.002)),(True,config.get('fade_out',.018))]:
            length=min(len(clip),round(RATE*duration))
            view=clip[::-1] if reverse else clip
            view[:length]*=np.linspace(0,1,length)
        offset=round((event.global_frame-first)*RATE/fps)
        if offset<0 or offset+len(clip)>len(stem):
            raise ValueError('Cue outside allowed scene')
        stem[offset:offset+len(clip)]+=clip
    return stem
