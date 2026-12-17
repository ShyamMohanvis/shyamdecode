"""Render the same absolute PCM samples for an episode or a subrange."""
from pathlib import Path
import tempfile
import wave

import numpy as np

from .timeline import EVENTS, FPS, ROOT

SOURCE = ROOT / "audio/episode_001_eleven_final_loudnorm.wav"


def audio_slice(start_frame, frames):
    with wave.open(str(SOURCE), "rb") as source:
        rate = source.getframerate()
        if (rate, source.getnchannels(), source.getsampwidth()) != (48000, 2, 3):
            raise ValueError("Expected the mastered 24-bit stereo WAV.")
        first = start_frame * rate // FPS
        stop = (start_frame + frames) * rate // FPS
        source.setpos(first)
        packed = np.frombuffer(source.readframes(stop - first), dtype=np.uint8).reshape(-1, 2, 3)
    if len(packed) != stop - first:
        raise ValueError("Narration source does not cover the requested range.")
    sample = packed.astype(np.int32)
    pcm = sample[:,:,0] | sample[:,:,1] << 8 | sample[:,:,2] << 16
    pcm = ((pcm ^ 0x800000) - 0x800000).astype(np.float64) / 8388608
    event = EVENTS["dock_sfx"]
    cue = EVENTS["dock"] * rate // FPS
    begin, end = max(first, cue), min(stop, cue + event["duration_samples"])
    if begin < end:
        t = (np.arange(begin, end) - cue) / rate
        tone = np.sin(2 * np.pi * event["frequency_hz"] * t)
        env = np.sin(np.pi * (np.arange(begin, end) - cue) / event["duration_samples"]) ** 2
        pcm[begin-first:end-first] += (event["amplitude"] * tone * env)[:, None]
    # A fixed headroom allowance treats full renders and segments identically.
    return np.round(pcm * 0.97 * 32767).astype("<i2")


def write_slice(start_frame, frames):
    pcm = audio_slice(start_frame, frames)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temporary:
        path = Path(temporary.name)
    with wave.open(str(path), "wb") as output:
        output.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())
    return path

