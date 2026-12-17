"""Conservative CFR pause editing. All ranges are half-open source frame intervals."""
from dataclasses import dataclass
import math
import re
import numpy as np


def words(alignment):
    text = ''.join(alignment['characters'])
    return [(m[0], alignment['character_start_times_seconds'][m.start()],
             alignment['character_end_times_seconds'][m.end()-1])
            for m in re.finditer(r'\S+', text)]


def plan(audio, rate, fps, alignment, holds, thumbnails):
    if rate % fps or audio.ndim != 1:
        raise ValueError('Requires mono narration with an integral samples-per-frame ratio')
    step = rate // fps
    peaks = np.max(np.abs(audio[:len(audio)//step*step].reshape(-1,step)),axis=1)
    quiet = peaks < 10**(-65/20)
    cuts, log = [], []
    for left,right in zip(words(alignment),words(alignment)[1:]):
        gap = right[1]-left[2]
        if gap < .5:
            continue
        entry = dict(before=left[0], after=right[0], gap_seconds=round(gap,4))
        log.append(entry)
        lo,hi = math.ceil((left[2]+.10)*fps), math.floor((right[1]-.10)*fps)
        best = None
        for x in range(lo,hi):
            for y in range(x+3,min(hi,x+math.floor((gap-.35)*fps))+1):
                if not quiet[x-1:y+1].all() or any(x < b and y > a for a,b in holds):
                    continue
                # Inspect all intervening frames, including endpoints, to protect visual events.
                delta=np.abs(thumbnails[x-1:y+1].astype('int16')-thumbnails[x-1])
                if delta.max()>5 or delta.mean()>.15:
                    continue
                if best is None or y-x>best[1]-best[0]:
                    best=(x,y)
        if best:
            cuts.append(best)
        entry['removed_frames']=best
        entry['decision']='shorten quiet interior' if best else 'retain: protected hold or insufficient quiet, static interior'
    return cuts,log


def mapped(value,cuts):
    return value-sum(max(0,min(value,b)-a) for a,b in cuts)


def retime(alignment,cuts,fps):
    result=dict(alignment)
    for key in ('character_start_times_seconds','character_end_times_seconds'):
        result[key]=[mapped(t*fps,cuts)/fps for t in alignment[key]]
    for old,new in zip(words(alignment),words(result)):
        if old[0]!=new[0] or abs((old[2]-old[1])-(new[2]-new[1]))>1e-7:
            raise ValueError('Edit intersects aligned speech')
    return result
