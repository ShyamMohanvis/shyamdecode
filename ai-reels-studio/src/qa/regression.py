"""Decoded frame identity is a strict regression gate for timing-only repairs."""
import subprocess


def frame_hashes(path):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v:0',
                                    '-f','framemd5','-']).decode()
    return [line.split(',')[-1].strip() for line in data.splitlines() if not line.startswith('#')]


def verify_picture(source, candidate, kept):
    previous = frame_hashes(source)
    if frame_hashes(candidate) != [previous[i] for i in kept]:
        raise ValueError('Retained picture, captions or branding changed')


def validate_captions(cues, outro_frame):
    last = 0
    for cue in cues:
        start,end = cue['output_frames']
        if start < last or end <= start or end > outro_frame or not 1 <= len(cue['lines']) <= 2:
            raise ValueError('Caption duration, overlap, outro or line-count regression')
        last = end
