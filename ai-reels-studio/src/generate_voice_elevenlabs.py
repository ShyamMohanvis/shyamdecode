import json
import subprocess
import wave
from pathlib import Path

import numpy as np

if __package__:
    from .provider_boundary import deny_synthesis
else:
    from provider_boundary import deny_synthesis


ROOT = Path(__file__).resolve().parents[1]
EPISODE = json.loads((ROOT / "config" / "episode.json").read_text(encoding="utf-8"))
OUT = ROOT / "audio"
OUT.mkdir(parents=True, exist_ok=True)
RATE = 48000
TOTAL = int(EPISODE["duration"] * RATE)
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"
VOICE_NAME = "Liam"
MODEL_ID = "eleven_multilingual_v2"
SETTINGS = {
    "stability": 0.48,
    "similarity_boost": 0.78,
    "style": 0.12,
    "speed": 1.04,
    "use_speaker_boost": True,
}


def read_env():
    env = {}
    env_path = ROOT / ".env"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip()
    return env


def duration(path):
    output = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], text=True)
    return float(output.strip())


def synthesize(text, target, api_key):
    if target.exists():
        raise FileExistsError(target)
    deny_synthesis()


def main():
    env = read_env()
    api_key = env.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is missing from .env")

    mix = np.zeros((TOTAL, 2), dtype=np.float32)
    timings = []
    all_words = []
    for index, shot in enumerate(EPISODE["shots"], start=1):
        source = OUT / f"eleven_voice_{index:02}.mp3"
        synthesize(shot["narration"], source, api_key)
        src_duration = duration(source)
        slot = shot["end"] - shot["start"] - 0.18
        factor = max(1.0, src_duration / slot)
        if factor > 1.24:
            raise RuntimeError(
                f"ElevenLabs line {shot['id']} needs {factor:.2f}x speed; shorten it."
            )
        adjusted = OUT / f"eleven_voice_{index:02}_fit.wav"
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(source),
            "-af", f"atempo={factor:.6f}",
            "-ar", str(RATE), "-ac", "2", str(adjusted),
        ], check=True)
        with wave.open(str(adjusted), "rb") as wav:
            raw = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
            segment = raw.reshape(-1, 2).astype(np.float32) / 32768.0
        start = shot["start"] + 0.12
        first = int(start * RATE)
        last = min(TOTAL, first + len(segment))
        mix[first:last] += segment[:last - first] * 0.82
        timings.append({
            "shot": shot["id"],
            "source_duration": round(src_duration, 3),
            "timeline_duration": round((last - first) / RATE, 3),
            "starts_at": round(start, 3),
            "playback_rate": round(factor, 3),
        })

    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix *= 0.92 / peak
    pcm = np.clip(mix * 32767, -32768, 32767).astype("<i2")
    voice_path = OUT / "voice_master_eleven.wav"
    with wave.open(str(voice_path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())

    config = {
        "provider": "ElevenLabs",
        "voice_name": VOICE_NAME,
        "voice_id": VOICE_ID,
        "model_id": MODEL_ID,
        "voice_settings": SETTINGS,
        "status": "provisional_not_human_approved",
    }
    (ROOT / "config" / "voice_elevenlabs.json").write_text(
        json.dumps(config, indent=2), encoding="utf-8")
    (OUT / "eleven_word_timing.json").write_text(
        json.dumps({"voice": VOICE_NAME, "sample_rate": RATE, "shots": timings},
                   indent=2, ensure_ascii=False),
        encoding="utf-8")
    print(json.dumps(timings, indent=2))


if __name__ == "__main__":
    main()
