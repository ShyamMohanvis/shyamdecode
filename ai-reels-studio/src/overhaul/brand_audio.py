import argparse
import math
import wave
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
RATE = 48_000
SIGNATURE_DURATION = 2.5
INSERT_AT = 45.5


def _place(mix, start_time, signal):
    start = int(start_time * RATE)
    end = min(len(mix), start + len(signal))
    if start < len(mix):
        mix[start:end] += signal[:end - start]


def create_signature():
    count = round(SIGNATURE_DURATION * RATE)
    result = np.zeros((count, 2), dtype=np.float64)

    click_time = np.arange(round(0.075 * RATE), dtype=np.float64) / RATE
    click = 0.045 * np.exp(-click_time * 52) * np.sin(
        2 * math.pi * (1850 * click_time + 600 * click_time**2))
    _place(result, 0.075, np.column_stack((click, click)))

    rise_duration = 0.86
    rise_time = np.arange(round(rise_duration * RATE), dtype=np.float64) / RATE
    rise_phase = 2 * math.pi * (
        310 * rise_time
        + 0.5 * ((880 - 310) / rise_duration) * rise_time**2
    )
    rise_env = np.sin(math.pi * rise_time / rise_duration) ** 1.3
    rise = 0.034 * rise_env * np.sin(rise_phase)
    _place(result, 0.46, np.column_stack((rise, rise)))

    impact_duration = 0.42
    impact_time = np.arange(round(impact_duration * RATE), dtype=np.float64) / RATE
    impact_frequency = 154 - 80 * impact_time / impact_duration
    impact_phase = 2 * math.pi * np.cumsum(impact_frequency) / RATE
    impact_env = np.exp(-impact_time * 13) * np.minimum(1, impact_time / 0.004)
    impact = 0.075 * impact_env * np.sin(impact_phase)
    ping = 0.016 * np.exp(-impact_time * 26) * np.sin(
        2 * math.pi * 1320 * impact_time)
    final = impact + ping
    _place(result, 1.76, np.column_stack((final, final)))

    fade_start = round(2.35 * RATE)
    result[fade_start:] *= np.linspace(1, 0, count - fade_start)[:, None]
    peak = float(np.max(np.abs(result)))
    if peak >= 0.25:
        raise ValueError(f"Brand signature peak unexpectedly high: {peak:.3f}")
    return result


def write_wave(path, samples, sample_width=2):
    bits = sample_width * 8
    scale = 1 << (bits - 1)
    pcm = np.clip(samples * scale, -scale, scale - 1)
    if sample_width == 2:
        encoded = pcm.astype("<i2").tobytes()
    elif sample_width == 3:
        values = pcm.astype(np.int32).reshape(-1).astype(np.int64)
        values &= 0xFFFFFF
        packed = np.column_stack((
            values & 0xFF, (values >> 8) & 0xFF, (values >> 16) & 0xFF,
        )).astype(np.uint8)
        encoded = packed.tobytes()
    elif sample_width == 4:
        encoded = pcm.astype("<i4").tobytes()
    else:
        raise ValueError(f"Unsupported PCM sample width: {sample_width}")
    with wave.open(str(path), "wb") as target:
        target.setnchannels(2)
        target.setsampwidth(sample_width)
        target.setframerate(RATE)
        target.writeframes(encoded)


def mix_episode(source_path, target_path, signature):
    with wave.open(str(source_path), "rb") as source:
        if (source.getframerate() != RATE or source.getnchannels() != 2
                or source.getsampwidth() not in (2, 3, 4)):
            raise ValueError("Episode mix must be stereo 48 kHz integer PCM.")
        sample_width = source.getsampwidth()
        frame_count = source.getnframes()
        raw = source.readframes(frame_count)

    if sample_width == 2:
        base = np.frombuffer(raw, dtype="<i2").reshape(-1, 2).astype(np.float64) / 32768
    elif sample_width == 3:
        packed = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        values = packed[:, 0] | (packed[:, 1] << 8) | (packed[:, 2] << 16)
        values = (values ^ 0x800000) - 0x800000
        base = values.reshape(-1, 2).astype(np.float64) / 8388608
    else:
        base = np.frombuffer(raw, dtype="<i4").reshape(-1, 2).astype(np.float64) / 2147483648

    mixed = base.copy()
    _place(mixed, INSERT_AT, signature * 0.72)
    peak = float(np.max(np.abs(mixed)))
    if peak >= 0.98:
        raise ValueError(f"Branded episode mix would clip: peak={peak:.3f}")
    write_wave(target_path, mixed, sample_width)
    return peak


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "audio" / "final_mix.wav")
    parser.add_argument("--target", type=Path,
                        default=ROOT / "audio" / "episode_001_brand_v2_mix.wav")
    parser.add_argument("--output-dir", type=Path,
                        default=ROOT / "deliverables" / "episode_001_redesign"
                        / "brand_animation")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    signature = create_signature()
    signature_path = args.output_dir / "shyam_decoded_signature_48k.wav"
    write_wave(signature_path, signature)
    episode_path = args.target
    peak = mix_episode(args.source, episode_path, signature)
    print(f"Signature: {signature_path} ({SIGNATURE_DURATION:.3f}s, {RATE} Hz)")
    print(f"Branded episode mix: {episode_path} (sample peak {peak:.4f})")


if __name__ == "__main__":
    main()
