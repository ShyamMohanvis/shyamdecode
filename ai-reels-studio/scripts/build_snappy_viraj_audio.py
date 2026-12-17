import json
import subprocess
import urllib.request
import wave
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.provider_boundary import open_provider
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
ENV_PATH = STUDIO / ".env"
CONFIG_PATH = STUDIO / "config" / "voice.json"
OUT_DIR = STUDIO / "deliverables" / "full-reel-master"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RATE = 48000

key = ""
for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
    if line.startswith("ELEVENLABS_API_KEY="):
        key = line.split("=", 1)[1].strip()

voice_config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
VOICE_ID = voice_config.get("voice_id", "3AMU7jXQuQa3oRvRqUmb")
MODEL_ID = voice_config.get("model_id", "eleven_multilingual_v2")

SETTINGS = {
    "speed": 1.15,
    "stability": 0.45,
    "similarity_boost": 0.85,
    "style": 0.05,
    "use_speaker_boost": True,
}

# Optimized Punctuation + Phonetic Text
# Eliminates heavy full-stops that cause 1.2s dead air gaps
# Uses natural Devanagari phonetics for tricky words (क्लॉड कोड, इंसाइट्स, रील)
SNAPPY_BEATS = [
    {
        "id": "beat1_snappy",
        "text": "आपकी लास्ट रील क्यों फ़्लॉप हुई—ये फ़्री Claude Code plugin तुरंत बताएगा।",
    },
    {
        "id": "beat2_snappy",
        "text": "लास्ट 10 posts पर यही use करके 1.3 million views मिले—सिर्फ़ 9,000 followers पर।",
    },
    {
        "id": "beat3_snappy",
        "text": "Plugin है Content Skills, Insights के numbers paste करो और ये real issues पकड़ लेगा।",
    },
    {
        "id": "beat4_snappy",
        "text": "First 3 seconds में drop क्यों, बीच में drop off क्यों, क्या unoriginal content की penalty लगी?",
    },
    {
        "id": "beat5_snappy",
        "text": "ये exact fixes देगा, और repost से पहले trial reel run करके नया version test कराएगा।",
    },
    {
        "id": "beat6_snappy",
        "text": "Comment करो Grow, setup link direct DM में। Shyam Decoded.",
    },
]

def synthesize_text(text: str, output_path: Path):
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": SETTINGS,
    }
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST"
    )
    with open_provider(req, timeout=60) as resp:
        output_path.write_bytes(resp.read())

def tighten_waveform(samples: np.ndarray, rate: int, max_pause_ms=160) -> np.ndarray:
    """Clamps any internal silence > max_pause_ms down to max_pause_ms, trims edges."""
    mono = np.mean(samples, axis=1) if samples.ndim == 2 else samples
    win_len = int(rate * 0.02)
    thresh = 10 ** (-36 / 20)
    sq = mono ** 2
    kernel = np.ones(win_len) / win_len
    rms = np.sqrt(np.convolve(sq, kernel, mode='same'))
    is_silent = rms < thresh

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

    max_pause_samples = int(rate * (max_pause_ms / 1000.0))
    leading_keep = int(rate * 0.03)
    trailing_keep = int(rate * 0.05)
    keep_mask = np.ones(len(samples), dtype=bool)

    for idx, (s_start, s_end) in enumerate(runs):
        length = s_end - s_start
        if s_start == 0:
            if length > leading_keep:
                keep_mask[0 : s_end - leading_keep] = False
        elif s_end == len(samples):
            if length > trailing_keep:
                keep_mask[s_start + trailing_keep : len(samples)] = False
        else:
            if length > max_pause_samples:
                cut_start = s_start + max_pause_samples // 2
                cut_end = s_end - max_pause_samples // 2
                keep_mask[cut_start:cut_end] = False

    trimmed = samples[keep_mask]
    fade = int(rate * 0.005)
    fi = np.linspace(0, 1, fade)[:, None]
    fo = np.linspace(1, 0, fade)[:, None]
    trimmed[:fade] *= fi
    trimmed[-fade:] *= fo
    return trimmed

print("Synthesizing and tightening snappy beats...")
tightened_segments = []
cues = []
current_time = 0.0

for i, b in enumerate(SNAPPY_BEATS, 1):
    mp3_path = OUT_DIR / f"{b['id']}.mp3"
    wav_path = OUT_DIR / f"{b['id']}.wav"
    synthesize_text(b["text"], mp3_path)
    
    # Convert to 48kHz stereo float
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
        "-ar", str(RATE), "-ac", "2", str(wav_path)
    ], check=True)
    
    with wave.open(str(wav_path), "rb") as wf:
        nframes = wf.getnframes()
        data = wf.readframes(nframes)
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
        stereo = samples.reshape(-1, 2)
    wav_path.unlink()
    
    raw_dur = len(stereo) / RATE
    tightened = tighten_waveform(stereo, RATE, max_pause_ms=160)
    tight_dur = len(tightened) / RATE
    print(f"Beat {i} ({b['id']}): {raw_dur:.2f}s -> {tight_dur:.2f}s (trimmed {raw_dur - tight_dur:.2f}s)")
    
    start_t = current_time
    end_t = current_time + tight_dur
    cues.append({
        "beat": i,
        "name": b["id"],
        "start": round(start_t, 3),
        "end": round(end_t, 3),
        "duration": round(tight_dur, 3)
    })
    
    tightened_segments.append(tightened)
    # Inter-beat natural pause: 140ms
    pause_samples = int(RATE * 0.14)
    silence = np.zeros((pause_samples, 2), dtype=np.float32)
    tightened_segments.append(silence)
    current_time = end_t + 0.14

# Final 1.8s clean outro hold
outro_pause = int(RATE * 1.80)
tightened_segments.append(np.zeros((outro_pause, 2), dtype=np.float32))

full_audio = np.vstack(tightened_segments)
total_dur = len(full_audio) / RATE
print(f"\nTotal Snappy Master Audio Duration: {total_dur:.2f}s")

# Save un-normalized master wav
unnorm_wav = OUT_DIR / "viraj_snappy_raw.wav"
int16_out = np.clip(full_audio * 32767, -32768, 32767).astype(np.int16)
with wave.open(str(unnorm_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(RATE)
    wf.writeframes(int16_out.tobytes())

# EBU R128 normalization to -14.0 LUFS
master_norm_wav = OUT_DIR / "shyam_viraj_snappy_master.wav"
cmd_norm = [
    "ffmpeg", "-y", "-v", "error",
    "-i", str(unnorm_wav),
    "-af", "loudnorm=I=-14:LRA=6:TP=-1.0",
    "-ar", str(RATE), "-ac", "2",
    str(master_norm_wav)
]
subprocess.run(cmd_norm, check=True)
unnorm_wav.unlink()
print(f"Exported Normalized Snappy Master: {master_norm_wav}")

(OUT_DIR / "snappy_cues.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
print("Saved cues to snappy_cues.json")
