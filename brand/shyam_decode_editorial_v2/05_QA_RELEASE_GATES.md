# Global QA / Release Gates — Mandatory Checklist (Locked Standard)

Record PASS/FAIL with concrete evidence before releasing any Shyam Decode video.

---

## 1. Studio Identity & Layout Gates (HARD FAIL IF BREACHED)

- [ ] **Background Purity:** Backgrounds are 100% clean paper plates (Cream `#ECD794` or Deep Red `#AE0805`). **ZERO ghost typography, faded words, watermark text overlays, or giant background lettering.**
- [ ] **Zero Text Collisions:** Every card, pill, headline, and subtitle banner has isolated vertical space. **Minimum 150px clearance** between card bottoms and subtitle banners. No badge cuts into or overlaps a card.
- [ ] **Minimalist Text Density:** Maximum 1 primary headline, 1 hero visual, and 1 subtitle per beat. No 5+ line bullet lists, no multi-sentence paragraphs on cards.
- [ ] **Typographic Stability:** On-screen subtitles must be rendered in clean, punchy **Latin Hinglish** (`Segoe UI Bold` 34pt). Zero decomposed or broken Devanagari ligatures/matras (`कयिा`, `लेकनि`).
- [ ] **Navigation Present:** Three-stage bottom progress rail at `Y = 1750` with `@shyam.decode` watermark at `Y = 1785`.
- [ ] **Frame-0 3:4 Grid Cover Safe Gate:** Cover / Frame 0 keeps 3–6 bold words strictly inside `X: 90..990, Y: 300..1580` (`3:4` center crop) and NEVER shows `UNVERIFIED` or debug labels.

---

## 2. Pacing & Duration Gates (HARD FAIL IF BREACHED)

- [ ] **Duration Window:** Final video length is **strictly between 45.0s and 55.0s** (target ~47–48s). Never exceed 55.0 seconds.
- [ ] **Fast Hook:** Impressive final output shown in the first 0.0–3.0 seconds.
- [ ] **Retention Driver:** Curiosity gap / cost contrast established before tool reveal.
- [ ] **Interactive CTA Simulator:** Typing comment box (`KEYWORD|`) + DM delivery checklist at end.

---

## 3. Content Authenticity Gates (HARD FAIL IF BREACHED)

- [ ] **Truthful Demonstration:** Authentic tool interface (e.g. 9:16 vertical canvas, real timeline tracks) shown. No fabricated success states or non-existent features.
- [ ] **Asset Provenance:** Authentic input asset (e.g. real camera product still) correctly represented.
- [ ] **Audio Calibration:** ElevenLabs Viraj voiceover at 1.15× speed, normalized to **-15.0 LUFS**, true peak **-1.0 dBTP**, background music ducked to -18 dB under speech.

---

## 4. Technical Encoding Gates (VERIFIED VIA FFPROBE)

- [ ] **Resolution:** Exact `1080 × 1920` (9:16 vertical).
- [ ] **Frame Rate:** Constant `30.00 FPS`.
- [ ] **Video Codec:** `H.264` (High Profile, YUV420p, NVENC or libx264).
- [ ] **Audio Codec:** `AAC-LC`, 48,000 Hz, Stereo, 192 kbps.
- [ ] **Deliverable Package:** Master MP4 in `final/` directory, high-res 3×3 QA `contact_sheet.png`, and comprehensive release report.
