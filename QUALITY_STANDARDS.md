# QUALITY_STANDARDS.md — Visual, Motion, Audio & Release Gate Criteria

Every Shyam Decode Reel must pass automated technical gates before human creative review. **Automated QA passing never substitutes for explicit owner approval.**

---

## 1. Video & Technical Specs

| Parameter | Standard | Enforced By |
| :--- | :--- | :--- |
| **Resolution** | `1080 × 1920` (9:16 vertical) | `qa/reel-quality/qa.py`, `editorial_v4/config.py` |
| **Frame Rate** | `30.000 fps` (constant) | `editorial_v4/renderer.mjs`, `viral_motion_engine.py` |
| **Color Space** | `bt709` (Rec.709) | `editorial_v4/renderer.mjs`, `config/editorial_v4.json` |
| **Duration** | `45.0 – 55.0s` (target ~47–48s) for full Reels | `.agents/rules/shyam_decode_video_style.md` |
| **Codec / Transport** | H.264 (`libx264`), `yuv420p`, CRF `18` | `editorial_v4/renderer.mjs` |

---

## 2. Spatial Layout & Safe-Zone Gates

1. **Vertical Zones (1080×1920):**
   - Top Safe Margin: `Y = 0..100` (empty)
   - Eyebrow Zone: `Y = 100..140`
   - Headline Zone: `Y = 160..330`
   - Hero Visual Zone: `Y = 380..1340`
   - **Mandatory Clearance Gap:** `Y = 1340..1515` (`>= 150px` empty space above subtitle banner)
   - Subtitle Banner Zone: `Y = 1517..1643` (`cy = 1580`)
   - Footer Rail Zone: `Y = 1740..1800` (`@shyam.decode`)
   - Bottom Safe Margin: `Y = 1800..1920` (empty)
2. **Frame-0 3:4 Profile Grid Cover Box:**
   - All essential Frame-0 cover text must stay inside `X: 90..990, Y: 300..1580`.
   - Zero `UNVERIFIED` or debug labels on Frame 0.
3. **Zero Text Collisions / Zero Tofu:**
   - No overlapping badges, no clipped DOM elements (`totalInspectIssues == 0` in `editorial_v4/qa_gate.py`), no missing-glyph tofu boxes (`▯`).

---

## 3. Motion & Pacing Gates

- **Motion Preflight:** `node ai-reels-studio/tools/lint-motion.mjs ai-reels-studio/production/scene-manifest.json ai-reels-studio/src` must exit `0` with `0` errors.
- **Deterministic Seek Self-Test:** `Motion.selfTest` must pass before capture (`editorial_v4/renderer.mjs`).
- **Pattern Interrupt Cadence:** No static unmoving frame held longer than `3.6s`.
- **Readable Hold:** Settled hero states held `1.2s – 1.5s` (`36–45 frames`).
- **No Strobing:** Never flash high-contrast plates `3+` times in `1s`.

---

## 4. Audio & Caption Gates

- **Integrated Loudness:** `-14.0` to `-15.0 LUFS` (EBU R128).
- **Max True Peak:** `-1.0` to `-1.5 dBTP`.
- **Music Ducking:** `-18` to `-19 dB` base, ducked `11 dB` under voiceover.
- **Foley Sync:** SFX transients aligned within `±1 frame` (`< 33ms`) of visual lock.
- **Captions:** Latin Hinglish (`2–4` words per cue), synchronized to verified SRT/word timestamps.

---

## 5. Automated QA Commands

```bash
# Full Studio QA Audit on a rendered MP4 + SRT
python qa/reel-quality/qa.py audit \
  --video path/to/output.mp4 \
  --episode epNNN \
  --captions path/to/captions.srt \
  --out path/to/qa_report.json

# Motionmaxxing Look & Contact Sheet Audit
python .agents/skills/motionmaxxing/scripts/look.py path/to/output.mp4 \
  --out path/to/look_qa --expect 47.0 --expect-audio
```

Any `P0`, `P1`, `FAIL`, or `UNKNOWN` technical check blocks release. Human `review_checks` remain `UNKNOWN` (`PENDING_HUMAN_REVIEW`) until explicitly signed off by the owner.
