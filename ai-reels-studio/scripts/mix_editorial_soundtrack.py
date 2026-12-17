"""
Audio Mixing Engine for Shyam Editorial Motion Standard (Candidate V2.4)
Mixes frame-accurate tactile sound events onto an 8.000s timeline @ 48,000 Hz Stereo.
STRICT OUTRO POLICY:
  - F210 to F239 (7.000s to 8.000s) is strictly SILENT (0.0000 amplitude) per config/shyam_brand.v1.json.
Outputs:
  - deliverables/v2-motion-candidate/editorial_sound_master.wav
  - Measured loudness telemetry via ffmpeg ebur128
"""
import subprocess as sp
import json
import re
from pathlib import Path
import numpy as np
import wave

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "deliverables" / "v2-motion-candidate"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RATE = 48000
DURATION_SEC = 8.000
TOTAL_SAMPLES = int(RATE * DURATION_SEC)
FPS = 30
OUTRO_START_FRAME = 210
OUTRO_START_SAMPLE = int((OUTRO_START_FRAME / float(FPS)) * RATE) # 336000

ATTENTION_SOUNDS = ROOT.parent / ".agents" / "skills" / "attention-machine" / "assets" / "sounds"
KEYBOARD_SOUNDS = ROOT / "assets" / "sound" / "keyboard-v1"

def decode_audio_stereo(path: Path) -> np.ndarray:
    """Decodes audio file to 48kHz 2-channel float32 numpy array [-1.0, 1.0]."""
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", str(path),
        "-vn",
        "-ar", str(RATE),
        "-ac", "2",
        "-f", "f32le",
        "-"
    ]
    raw = sp.check_output(cmd)
    data = np.frombuffer(raw, dtype=np.float32)
    return data.reshape(-1, 2)

def mix_soundtrack() -> Path:
    print(f"Synthesizing 8.000s stereo soundtrack @ {RATE} Hz (Outro starts at {OUTRO_START_FRAME} / {OUTRO_START_SAMPLE} samples)...")
    master = np.zeros((TOTAL_SAMPLES, 2), dtype=np.float32)
    
    # Sound cue definitions: (frame, file_path, gain_db, fade_out_sec)
    # Strictly NO cues at or after OUTRO_START_FRAME (210)
    cues = [
        # S1: T=0.833s (F25) Cliff drop starts
        (25, ATTENTION_SOUNDS / "click.wav", -8.0, 0.08),
        # S1: T=1.500s (F45) -82% Drop callout locks
        (45, ATTENTION_SOUNDS / "thud.wav", -9.0, 0.12),
        # S2: T=3.000s (F90) Hard editorial cut to cream paper
        (90, KEYBOARD_SOUNDS / "medium.mp3", -7.0, 0.10),
        # S2: T=4.500s (F135) Simplified RESULT docking into Slot 1
        (135, ATTENTION_SOUNDS / "pop.wav", -8.5, 0.08),
        # S2: T=4.967s (F149) Takeaway card reveal
        (149, KEYBOARD_SOUNDS / "soft.mp3", -10.0, 0.12),
        # S3: F210 to F239 -> STRICTLY SILENT (approved_sound: null)
    ]
    
    for frame_idx, sound_path, gain_db, fade_out in cues:
        if frame_idx >= OUTRO_START_FRAME:
            raise ValueError(f"Outro policy violation: cue scheduled at frame {frame_idx} >= {OUTRO_START_FRAME}")
            
        if not sound_path.exists():
            print(f"Warning: sound file not found: {sound_path}")
            continue
            
        sample_offset = int((frame_idx / float(FPS)) * RATE)
        clip = decode_audio_stereo(sound_path)
        
        linear_gain = 10.0 ** (gain_db / 20.0)
        clip = clip * linear_gain
        
        if fade_out > 0:
            fade_len = min(len(clip), int(fade_out * RATE))
            fade_curve = np.linspace(1.0, 0.0, fade_len, dtype=np.float32).reshape(-1, 1)
            clip[-fade_len:] *= fade_curve
            
        # Ensure clip does not bleed into outro
        max_allowed_len = min(len(clip), OUTRO_START_SAMPLE - sample_offset)
        if max_allowed_len > 0:
            master[sample_offset : sample_offset + max_allowed_len] += clip[:max_allowed_len]
            print(f"  Placed cue '{sound_path.name}' at frame {frame_idx} (T={frame_idx/FPS:.3f}s, {gain_db} dBFS)")

    # Verify that outro region is 100% silent
    outro_max_amp = float(np.max(np.abs(master[OUTRO_START_SAMPLE:])))
    if outro_max_amp > 1e-7:
        raise ValueError(f"Outro silence verification failed! Max amplitude after F{OUTRO_START_FRAME} is {outro_max_amp}")
    print(f"Outro silence verification PASSED: Max amplitude after F{OUTRO_START_FRAME} = {outro_max_amp:.8f}")

    # Normalize true peak to -8.0 dBFS
    peak = np.max(np.abs(master[:OUTRO_START_SAMPLE]))
    target_peak = 10.0 ** (-8.0 / 20.0)
    if peak > 0:
        master[:OUTRO_START_SAMPLE] = master[:OUTRO_START_SAMPLE] * (target_peak / peak)
        print(f"  Calibrated active peak to -8.0 dBFS")

    # Save as 16-bit PCM WAV
    out_wav = OUT_DIR / "editorial_sound_master.wav"
    int16_master = np.clip(master * 32767.0, -32768.0, 32767.0).astype(np.int16)
    
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(int16_master.tobytes())
        
    print(f"Master WAV written: {out_wav} ({out_wav.stat().st_size} bytes)")
    return out_wav

def measure_loudness(wav_path: Path) -> dict:
    cmd = [
        "ffmpeg", "-nostats",
        "-i", str(wav_path),
        "-filter_complex", "ebur128=peak=true",
        "-f", "null",
        "-"
    ]
    res = sp.run(cmd, capture_output=True, text=True)
    summary_lines = res.stderr.split("Summary:")[-1]
    
    i_match = re.search(r"I:\s+([-\d.]+)\s+LUFS", summary_lines)
    lra_match = re.search(r"LRA:\s+([-\d.]+)\s+LU", summary_lines)
    peak_match = re.search(r"Peak:\s+([-\d.]+)\s+dBFS", summary_lines)
    
    telemetry = {
        "integrated_lufs": float(i_match.group(1)) if i_match else None,
        "loudness_range_lu": float(lra_match.group(1)) if lra_match else None,
        "true_peak_dbfs": float(peak_match.group(1)) if peak_match else None,
        "sample_rate_hz": RATE,
        "channels": 2,
        "duration_seconds": DURATION_SEC,
        "outro_silent": True
    }
    print("EBU R128 Telemetry:", json.dumps(telemetry, indent=2))
    return telemetry

if __name__ == "__main__":
    wav = mix_soundtrack()
    measure_loudness(wav)
