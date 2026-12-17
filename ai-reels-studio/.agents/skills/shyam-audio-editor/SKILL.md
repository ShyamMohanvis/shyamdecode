---
name: shyam-audio-editor
description: "Audits narration integrity, calibrates ElevenLabs Viraj pacing (1.08x-1.15x targeting 45-55s runtime), normalizes to -15.0 LUFS, ducks music beds cleanly, trims dead air safely, and aligns Hinglish captions for @shyam.decode reels."
---

# Shyam Audio Editor: Speech Integrity & Pacing Control (`@shyam.decode`)

Guarantees crisp, natural creator-paced Hinglish audio tuned for **45.0–55.0s** high-retention `@shyam.decode` Reels using ElevenLabs **Viraj** (`3AMU7jXQuQa3oRvRqUmb`).

---

## 1. Narration Calibration & Silence Pacing Targets

| Pause / Segment Classification | Target Window | Action Required |
|---|---|---|
| **Inside Connected Phrase** | 0–120ms | Keep 100% intact for conversational flow. |
| **Between Clauses** | 100–220ms | Natural breath pause; keep intact. |
| **Between Sentences / Micro-Peaks** | 160–320ms | Trim cleanly if `> 350ms` to protect Modern Story Arc momentum. |
| **Before AI Reveal / CTA Pivot** | 250–400ms | Deliberate beat anticipation pause; do not crush. |
| **Unexplained Technical Dead Air** | `> 500ms` | Trim automatically using zero-crossing splice. |
| **Speech Breath / Consonant Tail** | Variable | **NEVER CLIP.** Preserves crisp plosives and fricatives. |

- **Approved Voice & Speed:** ElevenLabs Viraj calibrated smoothly in **`1.08× – 1.15×`** natural range to keep final Reels strictly inside **`45.0s – 55.0s`** (`~47–52s` target). Never aggressively time-stretch past natural cadence just to force a runtime; flag over-long scripts upstream to `shyam-reels-scripting`.

---

## 2. Audio Mastering, Music Ducking & PCM Integrity

1. **FFmpeg EBU R128 Target:**
   - Normalize final mixed stereo master (`48,000 Hz` PCM WAV before AAC `192k` mux) with `loudnorm=I=-15:TP=-1.0:LRA=7` (compliant across `-14.0` to `-16.0 LUFS`, True Peak `<= -1.0 dBTP`).
2. **BGM & SFX Ducking:**
   - Mix clean background music bed / authentic demo stems `-18 dB` (`~0.18–0.20` gain or sidechain-compressed) underneath Viraj's voice, with smooth fade-ins (`0.5–1.0s`), musical swells on transition beats, and clean fade-out (`1.5–2.0s`) at `t_end` (or keep approved pure-silence outro variant when episode uses silent outro card).
3. **Zero-Crossing Cross-Fades & Preserved Stems:**
   - Apply `5–10ms` splice fades so zero clicks occur.
   - Always preserve untouched raw provider audio stems in `audio/` and record exact `beat_timeline.json` timestamps (`start_sec`, `end_sec`, `start_frame`, `end_frame` at `30 FPS`).

---

## 3. Caption Alignment Lock (`cy = 1580`)

- Derive every subtitle chunk's frame boundaries strictly from actual measured waveform durations (`beat_timeline.json`) — never guess timings blindly from raw word counts.
- Break long sentences into `3–6` word Latin Hinglish chunks aligned cleanly inside each beat's `[start_frame, end_frame)` window.

## Evidence checks

Verify final mixed master duration (`45.0s–55.0s`), FFprobe sample rate (`48000 Hz`), `loudnorm` / `ebur128` integrated LUFS and true peak (`<= -1.0 dBTP`), and confirm zero clipped tails or drift between `beat_timeline.json` and `render_epXXX.py`.
