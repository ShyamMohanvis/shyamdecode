"""Shared visual timeline. These frame offsets drive the picture and the cue export."""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class SoundEvent:
    event_id: str
    episode_id: str
    scene_id: str
    global_frame: int
    event_type: str
    object_id: str
    action: str
    category: str
    priority: int
    duration_seconds: float
    requires_sound: bool

def codegeex_frames(convert, settle):
    return convert + 37, tuple(settle + 15 + i*9 for i in range(3))

def codegeex_events(episode, convert, settle):
    change, rows = codegeex_frames(convert, settle)
    return [SoundEvent('codegeex.code_transform', episode,'codegeex',change,'transform','double(x)',
                       'Python switches to JavaScript','soft',1,.18,True),
            SoundEvent('codegeex.test_pass',episode,'codegeex',rows[-1],'settle','double(x)',
                       'Final matching result appears','medium',2,.24,True)]

def remap_events(events, spans):
    """Map each source action through ordered, half-open frame cuts; omit removed actions."""
    previous_source_end = 0
    previous_output_end = 0
    for span in spans:
        start, end = span['source_frames']
        output, stop = span['output_frames']
        if start < previous_source_end or end <= start or output != previous_output_end or stop-output != end-start:
            raise ValueError('Invalid cut-only frame map')
        previous_source_end, previous_output_end = end, stop
    result = []
    for event in events:
        for span in spans:
            start, end = span['source_frames']
            if start <= event.global_frame < end:
                frame = span['output_frames'][0] + event.global_frame-start
                result.append(replace(event, global_frame=frame))
                break
    return result
