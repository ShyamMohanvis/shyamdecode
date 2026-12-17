import json
import wave
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
VOICE_PATH = ROOT / "audio" / "voice_master.wav"
WORD_TIMING_PATH = ROOT / "audio" / "word_timing.json"
OUTPUT_DIR = ROOT / "review" / "upgrade_v3"
RATE = 48_000
START = 19.0
END = 27.0


def click(duration=0.085, frequency=1450, amplitude=0.14):
    count = int(duration * RATE)
    time = np.arange(count, dtype=np.float64) / RATE
    envelope = np.exp(-time * 44) * np.minimum(1, time / 0.001)
    signal = amplitude * envelope * (
        np.sin(2 * np.pi * frequency * time)
        + 0.24 * np.sin(2 * np.pi * frequency * 2.4 * time)
    )
    return np.column_stack((signal, signal))


def impact(duration=0.24, amplitude=0.19):
    count = int(duration * RATE)
    time = np.arange(count, dtype=np.float64) / RATE
    frequency = 115 - 55 * time / duration
    phase = 2 * np.pi * np.cumsum(frequency) / RATE
    envelope = np.exp(-time * 17) * np.minimum(1, time / 0.004)
    signal = amplitude * envelope * np.sin(phase)
    return np.column_stack((signal, signal))


def whoosh(duration=0.52, amplitude=0.095, seed=1907):
    count = int(duration * RATE)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 1, count)
    filtered = np.convolve(noise, np.ones(72) / 72, mode="same")
    time = np.linspace(0, 1, count, endpoint=False)
    envelope = np.sin(np.pi * time) ** 1.8
    signal = amplitude * filtered / (np.max(np.abs(filtered)) + 1e-8) * envelope
    return np.column_stack((signal, signal))


def add(mix, time, signal):
    start = int(time * RATE)
    end = min(len(mix), start + len(signal))
    if start < len(mix):
        mix[start:end] += signal[:end - start]


def main():
    if not VOICE_PATH.is_file():
        raise FileNotFoundError(f"Existing voice master not found: {VOICE_PATH}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with wave.open(str(VOICE_PATH), "rb") as source:
        if source.getframerate() != RATE or source.getnchannels() != 2:
            raise ValueError("Voice master must be stereo 48 kHz PCM.")
        first = int(START * RATE)
        last = int(26.9 * RATE)
        source.setpos(first)
        voice = np.frombuffer(source.readframes(last - first), dtype="<i2")
        voice = voice.reshape(-1, 2).astype(np.float64) / 32768

    mix = np.zeros((int((END - START) * RATE), 2), dtype=np.float64)
    mix[:len(voice)] = voice * 0.88

    # SFX are keyed to the selected card launch, landing, then faster token locks.
    events = [
        (0.46, click()),
        (1.08, click(0.10, 1120, 0.11)),
        (2.12, whoosh()),
        (4.18, impact()),
        (4.20, click(0.11, 1760, 0.12)),
        (6.68, click(0.085, 1320, 0.13)),
        (7.30, click(0.075, 1580, 0.13)),
        (7.84, click(0.065, 1910, 0.12)),
    ]
    for time, signal in events:
        add(mix, time, signal)

    fade_start = int(7.86 * RATE)
    mix[fade_start:] *= np.linspace(1, 0, len(mix) - fade_start)[:, None]
    peak = float(np.max(np.abs(mix)))
    if peak > 0.90:
        mix *= 0.90 / peak
    pcm = np.clip(mix * 32767, -32768, 32767).astype("<i2")
    audio_path = OUTPUT_DIR / "proof_token_selection_audio.wav"
    with wave.open(str(audio_path), "wb") as target:
        target.setnchannels(2)
        target.setsampwidth(2)
        target.setframerate(RATE)
        target.writeframes(pcm.tobytes())

    timing = json.loads(WORD_TIMING_PATH.read_text(encoding="utf-8"))
    groups = [
        (18.85, 19.80),
        (21.20, 22.35),
        (22.34, 23.24),
        (25.20, 26.90),
    ]
    cues = []
    for group_start, group_end in groups:
        words = [word for word in timing["words"]
                 if group_start <= word["start"] and word["end"] <= group_end]
        if words:
            cues.append({
                "start": round(words[0]["start"], 3),
                "end": round(words[-1]["end"], 3),
                "text": " ".join(word["text"] for word in words),
            })
    captions_path = OUTPUT_DIR / "proof_token_selection_captions.json"
    captions_path.write_text(json.dumps(cues, indent=2, ensure_ascii=False),
                             encoding="utf-8")
    print(f"Created 8.000s proof audio and {len(cues)} word-timed caption cues.")


if __name__ == "__main__":
    main()
