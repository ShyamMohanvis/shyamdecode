import json
import math
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EP = json.loads((ROOT / "config" / "episode.json").read_text(encoding="utf-8"))
OUT = ROOT / "audio"
OUT.mkdir(parents=True, exist_ok=True)
RATE = 48000
LENGTH = 48.0
mix = np.zeros((int(LENGTH * RATE), 2), dtype=np.float32)
rng = np.random.default_rng(1408)


def add(start, signal, pan=0.0, gain=1.0):
    begin = max(0, int(start * RATE))
    end = min(len(mix), begin + len(signal))
    if end <= begin:
        return
    signal = signal[:end - begin] * gain
    left = math.sqrt((1 - pan) / 2)
    right = math.sqrt((1 + pan) / 2)
    mix[begin:end, 0] += signal * left
    mix[begin:end, 1] += signal * right


def click(duration=0.085, freq=1320, amp=0.25):
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    env = np.exp(-t * 42) * np.minimum(1, t / 0.001)
    return amp * env * (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.17 * t))


def thump(duration=0.32, freq=72, amp=0.28):
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    f = freq * (1 - 0.42 * t / duration)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    env = np.exp(-t * 12) * np.minimum(1, t / 0.006)
    return amp * env * np.sin(phase)


def whoosh(duration=0.52, amp=0.14, seed=1):
    n = int(duration * RATE)
    local_rng = np.random.default_rng(seed)
    raw = local_rng.normal(0, 1, n)
    low = np.convolve(raw, np.ones(72) / 72, mode="same")
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.8
    return amp * low / (np.max(np.abs(low)) + 1e-8) * env


def chime(duration=0.58, base=620, amp=0.17):
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    env = np.exp(-t * 5.2) * np.minimum(1, t / .01)
    return amp * env * (np.sin(2*np.pi*base*t) + .42*np.sin(2*np.pi*base*2.5*t))


for i, shot in enumerate(EP["shots"]):
    t = shot["start"]
    if i == 0:
        add(t + 0.26, click(0.06, 1700), -0.2)
        add(t + 1.10, whoosh(0.5, 0.1, 21), 0.1)
    elif i in (1, 2, 3):
        add(t + 0.18, whoosh(0.42, 0.095, 27 + i), -0.2 + i * .12)
        add(t + 0.8, click(0.07, 980 + i * 120), .1)
    elif i in (4, 5):
        add(t + 0.35, chime(0.44, 480 + i * 80), 0.2)
        add(t + 1.65, click(0.07, 860), -0.2)
    elif i == 6:
        add(t + 0.12, thump(.28, 85), 0)
        add(t + 2.2, click(.09, 1180), .1)
    elif i == 7:
        for j in range(5):
            event = t + 0.25 + j * 0.55
            add(event, click(.055, 820 + j * 95, .18), -0.35 + j * .15)
    elif i == 8:
        add(t + 0.15, whoosh(.6, .11, 42), 0)
        add(t + 1.15, chime(.7, 720, .13), .15)
    elif i == 9:
        add(t + 1.9, thump(.45, 54, .31), 0)
        add(t + 2.25, click(.12, 340, .22), 0)
    elif i == 10:
        add(t + .3, whoosh(.38, .08, 53), -.1)
        add(t + 2.2, chime(.5, 880, .10), .2)
    else:
        for j in range(4):
            add(t + .35 + j * .48, click(.07, 650 + j * 180, .15), -.2 + j * .13)
        add(t + 2.0, chime(.68, 740, .13), 0)

pcm = np.clip(mix * 32767, -32768, 32767).astype("<i2")
with wave.open(str(OUT / "sfx_mix.wav"), "wb") as target:
    target.setnchannels(2)
    target.setsampwidth(2)
    target.setframerate(RATE)
    target.writeframes(pcm.tobytes())
print(f"Generated original stereo SFX: {len(pcm)/RATE:.3f}s")
