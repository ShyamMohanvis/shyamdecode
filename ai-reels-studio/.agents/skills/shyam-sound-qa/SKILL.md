---
name: shyam-sound-qa
description: "Verifies sound design synchronization, attack alignment, frequency masking prevention, -15.0 LUFS mobile loudness compliance, and asset rights for @shyam.decode."
---

# Shyam Sound QA: Foley Choreography & Acoustic Quality (`@shyam.decode`)

Guarantees that audio effects, background tracks, and Viraj narration across **`@shyam.decode`** Reels sound punchy, intelligible, properly licensed, and physically locked to motion keyframes.

---

## 1. Action-to-Attack Synchronization Invariant

$$\left| t_{\text{transient}} - t_{\text{visual\_contact}} \right| \le 33\text{ms} \quad (\pm 1\text{ frame at } 30\text{ FPS})$$

- **Transient Trim:** Strip any 15–50ms pre-attack silence on clicks, pops, or whooshes so acoustic attack hits flush on visual impact/pill-pop/curve-node frame.
- **Micro-Peak Emphasis:** Sync subtle whooshes/percussive accents to Modern Story Arc contrast pivots (`Cream ↔ Red` flips, `Headfake` divergence, `COMMENT POST` button press) — never spam clicks on static text holds.

---

## 2. Voice Clarity & Stem Separation

1. **Stems Maintained:** Retain separate dry Viraj narration WAV, SFX/foley cues, and licensed/authorized BGM tracks in `audio/`.
2. **Aggressive Speech Priority:** Duck music beds **`-18 dB` under active voice** (or notch `150Hz–4kHz` conflict bands) so every consonant in natural Hinglish reads effortlessly on tiny phone speakers.
3. **Demo Audio Provenance:** When using genuine demo/original video audio (e.g., `@pramaankatha` soundtrack or live screen audio), record provenance in episode manifest and never lift reference competitors' copyrighted tracks.

---

## 3. Mobile Loudness Standards (FFmpeg Verification)

| Metric | Target Standard | Gate Check |
|---|---|---|
| **Integrated Loudness** | **`-15.0 LUFS`** (valid `-16.0` to `-14.0 LUFS`) | Verified via FFmpeg `ebur128` / `loudnorm` pass. |
| **True Peak Max** | **`<= -1.0 dBTP`** | Prevents AAC `192 kbps` encoding distortion. |
| **Loudness Range (LRA)** | `<= 7.0 LU` | Smooth level consistency on mobile feeds. |
| **Sample Rate & Stream** | `48,000 Hz`, Stereo `AAC-LC` | Verified via `ffprobe` on final MP4 container. |
| **Clean Tail Variant** | Interactive CTA swell or silent outro | Matches approved episode format (`45.0–55.0s` lock). |

## Evidence checks

Run `python -m unittest discover -s tests -p "test_sound_remapping.py" -v` when modifying studio audio code, inspect `ffprobe` audio stream metrics + `ebur128` summary on final MP4, and log `NOT_VERIFIED_LISTENING` if direct human playback hasn't occurred yet.
