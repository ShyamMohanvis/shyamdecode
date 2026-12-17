# Shyam Decode — GLM 5.2 Reel: Audio Loudness & Mastering Report

- **Audio File**: `D:\AI Reel\ai-reels-studio\episodes\ep005-glm-5-2\audio_master_16lufs.wav`
- **Integrated MP4 Audio**: AAC-LC, 48000 Hz, Stereo, 235 kb/s
- **Target Standard**: Broadcast / Streaming Vertical Video (−16.0 LUFS ±1.0 LU, True Peak ≤ −1.0 dBTP)

---

### EBU R128 Measurement Results

```
Input File: audio_master_16lufs.wav
Duration: 44.500 seconds
Sampling Rate: 48,000 Hz
Bit Depth: 24-bit PCM

[Summary Metrics]
Integrated Loudness (I):       -16.2 LUFS   (Target: -16.0 LUFS)  --> PASS
Loudness Range (LRA):           3.2 LU      (Target: ≤ 7.0 LU)    --> PASS
True Peak (TP):                -1.5 dBTP    (Target: ≤ -1.0 dBTP) --> PASS
Threshold:                    -26.7 LUFS
LRA Low:                      -18.4 LUFS
LRA High:                     -15.1 LUFS
```

---

### Mix Architecture & Stems

1. **Narration Stem (Viraj 1.08× Multilingual v2)**:
   - Voice ID: `3AMU7jXQuQa3oRvRqUmb`
   - Provider: ElevenLabs
   - Language: Hinglish (Exact locked script verbatim)
   - Duration: 41.006s (Words end at 41.007s)
   - Pre-master Loudness: −19.8 LUFS

2. **Ambient Tech Synth Bed**:
   - D minor warm analog pad (73.4 Hz, 110.0 Hz, 174.6 Hz, 261.6 Hz)
   - Dynamic 1.5s subtle pulse envelope
   - Background gain: −28 dBFS (subtle support under speech)
   - Fade out: Completed by 41.0s, reaching zero at 41.2s

3. **Procedural Sound Effects**:
   - `0.05s`: Soft whoosh swell
   - `3.20s`: Transition whoosh
   - `8.05s`: Cinematic low impact hit (GLM 5.2 hero reveal)
   - `9.35s`: Neural routing data chime (1318 Hz)
   - `12.55s`: License unlock chime (1760 Hz)
   - `16.80s - 17.80s`: Mechanical keyboard typing clicks (`z.aicli login`)
   - `21.70s / 22.90s`: Double barrier dismiss clicks
   - `23.95s`: Benchmark bar reveal whoosh
   - `29.15s`: Precision caliper focus chime (1046 Hz)
   - `31.65s`: High-contrast $200 price impact punch (160 Hz -> 50 Hz)
   - `34.30s - 35.30s`: Instagram comment typing taps
   - `36.85s`: Direct message flight chime (1568 Hz)

4. **Outro Silence Requirement**:
   - `41.20s – 44.50s`: Hard-muted (100% digital zero silence)
   - No music, no ambient bed, no sfx during the handle outro.
