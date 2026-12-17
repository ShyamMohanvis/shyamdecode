import subprocess
from pathlib import Path
import numpy as np
import wave

STUDIO = Path(__file__).resolve().parents[1]
OUT_DIR = STUDIO / "deliverables" / "full-reel-master"
RATE = 48000

# Let's test silenceremove filter on beat1_fast.mp3:
# We want to clamp pauses longer than 220ms down to 180ms, but preserve speech consonants!
# FFmpeg silenceremove can remove leading silence and trailing silence.
# For internal pauses, we can use a python waveform scanner to clamp any silence (> 220ms) down to 180ms with 10ms smooth cosine cross-fade!

def tighten_audio_waveform(input_wav: Path, output_wav: Path, max_pause_ms=200, crossfade_ms=10):
    with wave.open(str(input_wav), "rb") as wf:
        nframes = wf.getnframes()
        rate = wf.getframerate()
        data = wf.readframes(nframes)
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() == 2:
            mono = np.mean(samples.reshape(-1, 2), axis=1)
            stereo = samples.reshape(-1, 2)
        else:
            mono = samples
            stereo = np.column_stack([samples, samples])

    # RMS energy envelope (20ms window, 5ms hop)
    win_len = int(rate * 0.02)
    hop_len = int(rate * 0.005)
    energy = np.zeros(len(mono))
    # Threshold for silence: -38 dB
    thresh = 10 ** (-38 / 20)
    
    # Calculate rolling RMS
    sq = mono ** 2
    # Moving average
    kernel = np.ones(win_len) / win_len
    rms = np.sqrt(np.convolve(sq, kernel, mode='same'))
    is_silent = rms < thresh
    
    # Find contiguous silent regions
    max_pause_samples = int(rate * (max_pause_ms / 1000.0))
    fade_samples = int(rate * (crossfade_ms / 1000.0))
    
    # Detect runs of silence
    runs = []
    in_silence = False
    start_idx = 0
    for i, s in enumerate(is_silent):
        if s and not in_silence:
            in_silence = True
            start_idx = i
        elif not s and in_silence:
            in_silence = False
            runs.append((start_idx, i))
    if in_silence:
        runs.append((start_idx, len(is_silent)))
        
    # Trim leading silence (keep at most 40ms)
    leading_keep = int(rate * 0.04)
    trailing_keep = int(rate * 0.06)
    
    keep_mask = np.ones(len(stereo), dtype=bool)
    
    for idx, (s_start, s_end) in enumerate(runs):
        length = s_end - s_start
        if s_start == 0:
            # Leading silence
            if length > leading_keep:
                keep_mask[0 : s_end - leading_keep] = False
        elif s_end == len(stereo):
            # Trailing silence
            if length > trailing_keep:
                keep_mask[s_start + trailing_keep : len(stereo)] = False
        else:
            # Internal silence
            if length > max_pause_samples:
                cut_start = s_start + max_pause_samples // 2
                cut_end = s_end - max_pause_samples // 2
                keep_mask[cut_start:cut_end] = False
                
    trimmed_stereo = stereo[keep_mask]
    
    # Apply soft fade-in and fade-out (5ms)
    fi = np.linspace(0, 1, int(rate * 0.005))
    fo = np.linspace(1, 0, int(rate * 0.005))
    trimmed_stereo[:len(fi)] *= fi[:, None]
    trimmed_stereo[-len(fo):] *= fo[:, None]
    
    out_int16 = np.clip(trimmed_stereo * 32767, -32768, 32767).astype(np.int16)
    with wave.open(str(output_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(out_int16.tobytes())
        
    old_dur = len(stereo) / rate
    new_dur = len(trimmed_stereo) / rate
    print(f"Trimmed {input_wav.name}: {old_dur:.2f}s -> {new_dur:.2f}s (removed {old_dur - new_dur:.2f}s dead air)")
    return new_dur

# Convert fast mp3s to wav and tighten them
beats = ['beat1_fast.mp3', 'beat2_fast.mp3', 'beat3_fast.mp3', 'beat4_fast.mp3', 'beat5_fast.mp3', 'beat6_fast.mp3']
total_tightened = 0.0

for b in beats:
    src_mp3 = OUT_DIR / b
    tmp_wav = OUT_DIR / f"{Path(b).stem}_raw.wav"
    tight_wav = OUT_DIR / f"{Path(b).stem}_tight.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src_mp3), "-ar", str(RATE), "-ac", "2", str(tmp_wav)], check=True)
    d = tighten_audio_waveform(tmp_wav, tight_wav, max_pause_ms=180)
    total_tightened += d
    tmp_wav.unlink()

print(f"\nTotal Tightened Spoken Duration: {total_tightened:.2f}s")
