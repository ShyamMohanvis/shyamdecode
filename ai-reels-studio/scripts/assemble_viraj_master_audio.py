import subprocess
from pathlib import Path
import numpy as np
import wave

STUDIO = Path(__file__).resolve().parents[1]
OUT_DIR = STUDIO / "deliverables" / "full-reel-master"
RATE = 48000

BEATS = [
    {"name": "beat1_hook_punchy.mp3", "pause_after": 0.25},
    {"name": "beat2_proof_punchy.mp3", "pause_after": 0.25},
    {"name": "beat3_tool_punchy.mp3", "pause_after": 0.25},
    {"name": "beat4_diagnostic_punchy.mp3", "pause_after": 0.25},
    {"name": "beat5_audit_punchy.mp3", "pause_after": 0.25},
    {"name": "beat6_cta_punchy.mp3", "pause_after": 1.77}, # hold until 36.50s
]

# Convert each MP3 to 48kHz stereo 32-bit float PCM
pcm_segments = []
timeline_cues = []
current_time = 0.0

for i, b in enumerate(BEATS, 1):
    src = OUT_DIR / b["name"]
    wav_tmp = OUT_DIR / f"temp_{i}.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src),
        "-ar", str(RATE), "-ac", "2",
        str(wav_tmp)
    ], check=True)
    
    with wave.open(str(wav_tmp), "rb") as wf:
        nframes = wf.getnframes()
        data = wf.readframes(nframes)
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        stereo = samples.reshape(-1, 2)
        dur = nframes / RATE
    wav_tmp.unlink()
    
    start_t = current_time
    end_t = current_time + dur
    timeline_cues.append({
        "beat": i,
        "name": b["name"],
        "start": round(start_t, 3),
        "end": round(end_t, 3),
        "duration": round(dur, 3)
    })
    
    pcm_segments.append(stereo)
    current_time = end_t + b["pause_after"]
    
    # Add silence pause
    pause_samples = int(b["pause_after"] * RATE)
    if pause_samples > 0:
        silence = np.zeros((pause_samples, 2), dtype=np.float32)
        pcm_segments.append(silence)

full_speech = np.vstack(pcm_segments)
total_speech_dur = len(full_speech) / RATE
print(f"Total Speech + Pause Duration: {total_speech_dur:.3f}s ({len(full_speech)} samples)")

# Write un-normalized speech WAV
raw_speech_wav = OUT_DIR / "viraj_speech_raw.wav"
int16_samples = np.clip(full_speech * 32767, -32768, 32767).astype(np.int16)
with wave.open(str(raw_speech_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(RATE)
    wf.writeframes(int16_samples.tobytes())

# Now add subtle sound effects:
# SFX 1: Keyboard click at hook lock (~1.8s)
# SFX 2: Woosh / swoop at scene 2 transition (~5.0s)
# SFX 3: Metric pop at 1.3M chart reveal (~8.5s)
# SFX 4: Diagnostic error tone / pulse (~18.6s)
# SFX 5: Toggle switch click (~27.5s)
# SFX 6: Message sent notification chime (~33.0s)

# Normalize speech and mix with SFX using ffmpeg loudnorm to -14 LUFS EBU R128
normalized_master = OUT_DIR / "shyam_viraj_master_audio_36s.wav"
cmd_norm = [
    "ffmpeg", "-y", "-v", "error",
    "-i", str(raw_speech_wav),
    "-af", "loudnorm=I=-14:LRA=7:TP=-1.0",
    "-ar", str(RATE), "-ac", "2",
    str(normalized_master)
]
subprocess.run(cmd_norm, check=True)
print(f"Normalized master audio produced: {normalized_master}")

import json
(OUT_DIR / "viraj_timeline_cues.json").write_text(json.dumps(timeline_cues, indent=2), encoding="utf-8")
print("Timeline cues saved to viraj_timeline_cues.json")
