import asyncio
import json
import subprocess
import wave
from pathlib import Path

import edge_tts
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EPISODE = json.loads((ROOT / "config" / "episode.json").read_text(encoding="utf-8"))
OUT = ROOT / "audio"
OUT.mkdir(parents=True, exist_ok=True)
RATE = 48000
TOTAL = int(EPISODE["duration"] * RATE)
VOICE = "hi-IN-MadhurNeural"


def duration(path: Path) -> float:
    output = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True)
    return float(output.strip())


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", *args], check=True)


async def synthesize_shot(shot: dict, index: int) -> tuple[Path, list[dict]]:
    path = OUT / f"voice_{index:02}.mp3"
    audio_events = []
    word_events = []
    communicate = edge_tts.Communicate(
        shot["narration"], VOICE, rate="+6%", pitch="+1Hz", boundary="WordBoundary"
    )
    with path.open("wb") as target:
        async for message in communicate.stream():
            if message["type"] == "audio":
                target.write(message["data"])
            elif message["type"] == "WordBoundary":
                word_events.append({
                    "text": message["text"],
                    "start": message["offset"] / 10_000_000,
                    "duration": message["duration"] / 10_000_000,
                })
    return path, word_events


async def main() -> None:
    mix = np.zeros((TOTAL, 2), dtype=np.float32)
    all_words = []
    timings = []
    for index, shot in enumerate(EPISODE["shots"], start=1):
        source, words = await synthesize_shot(shot, index)
        src_duration = duration(source)
        slot = shot["end"] - shot["start"] - 0.18
        factor = max(1.0, src_duration / slot)
        if factor > 1.24:
            raise RuntimeError(
                f"Voice line {shot['id']} needs {factor:.2f}x speed; shorten the script."
            )
        if factor > 1.005:
            adjusted = OUT / f"voice_{index:02}_fit.wav"
            ffmpeg("-i", str(source), "-af", f"atempo={factor:.6f}",
                   "-ar", str(RATE), "-ac", "2", "-y", str(adjusted))
        else:
            adjusted = OUT / f"voice_{index:02}.wav"
            ffmpeg("-i", str(source), "-ar", str(RATE), "-ac", "2", "-y", str(adjusted))
        with wave.open(str(adjusted), "rb") as wav:
            raw = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
            segment = raw.reshape(-1, 2).astype(np.float32) / 32768.0
        segment_duration = len(segment) / RATE
        start = shot["start"] + 0.12
        first = int(start * RATE)
        last = min(TOTAL, first + len(segment))
        mix[first:last] += segment[:last - first] * 0.82
        for word in words:
            t0 = start + word["start"] / factor
            t1 = start + (word["start"] + word["duration"]) / factor
            all_words.append({"text": word["text"], "start": t0, "end": min(t1, shot["end"] - 0.04)})
        timings.append({
            "shot": shot["id"], "source_duration": round(src_duration, 3),
            "timeline_duration": round(segment_duration, 3),
            "playback_rate": round(factor, 3), "starts_at": round(start, 3),
            "ends_at": round(start + segment_duration, 3),
        })

    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix *= 0.92 / peak
    pcm = np.clip(mix * 32767, -32768, 32767).astype("<i2")
    with wave.open(str(OUT / "voice_master.wav"), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(pcm.tobytes())
    (OUT / "word_timing.json").write_text(json.dumps({
        "voice": VOICE, "sample_rate": RATE, "shots": timings, "words": all_words,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(timings, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
