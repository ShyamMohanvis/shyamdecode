# LOCKED ANIMATION PIPELINE: SHYAM.DECODED STUDIO STANDARD

> **Status:** PERMANENTLY LOCKED  
> **Applicability:** Mandatory for all future short-form reels, explainers, and motion graphics across the studio.

---

## 1. Visual Architecture & Choreography

All future animation renders must implement the reverse-engineered viral tech motion framework:

### Pattern 1: The 2×2 Performance Grid (The 1.5s Hook)
- **Structure:** 4 card containers split into left phone mockups and right analytics cards.
- **Top Row (Success / Hold):**
  - Cyan glowing border (`#38BDF8`, 2px stroke + soft glow).
  - High-retention bezier spline maintaining $\ge 78\%$ retention with vertical linear gradient fill fading to 0 opacity at the baseline.
  - Metrics: Bold view count (`45.0K`), like count (`1,722`), pill badge `HOLDS`.
- **Bottom Row (Flop / Failure):**
  - Glowing amber border (`#F59E0B`, 2.5px stroke + pulsing halo).
  - Cliff-dive drop curve plunging from 100% to $\le 20\%$ with amber gradient fill.
  - Metrics: Low view count (`2,697`), like count (`61`), pill badge `FLOPPED`.
  - Radiant yellow `?` badge with soft Gaussian-blur halo popping on the cliff drop via `ease_out_back`.

### Pattern 2: Micro Tinted Word-Highlight Caption Engine
- **Positioning:** Fixed upper-third dock ($Y \approx 145$), clear of top mobile system overlays ($Y < 180$).
- **Typography:** Sentence case / lowercase modern sans-serif (Segoe UI / Inter, size 34px, `#F0F4FC`).
- **Pill Container:** Single operational keyword enclosed in a color-matched translucent pill:
  - Fill: `rgba(56, 189, 248, 0.15)`.
  - Stroke: 1px solid `rgba(56, 189, 248, 0.85)`.
  - Radius: 6px with 4 corner selection handles (`2.5px` square handles).
  - Animation: Snaps open on the exact frame of the audio click transient.

### Pattern 3: Dynamic Continuity Zoom & Radial Sunburst Tool Reveal
- **Transition (Frames 66–86):** Camera zooms into the thumbnail mark via `ease_in_out_cubic`, fading secondary cards into rotating radial rays.
- **Sunburst Geometry:**
  - 16 radial triangular light rays (`#A04114` at 20% alpha) rotating smoothly at $0.45^\circ$ per frame.
  - Center: Layered warm radial glow (`#F56E23` bloom) breathing gently ($\pm 1.5\text{px}$).
  - Hero Mark: Central 12-petal rounded asterisk or tool vector icon with core bloom.
  - Typography: Bold white headline (`Claude Code`, 44px) + descriptor subtitle with serif italic accent (`Claude Code plugin`, Georgia Italic `#FFB48C`).
- **Readable Hold:** Exactly 45 frames (1.5 seconds) of stationary hold with floating micro-particles.

---

## 2. Anti-Slop & Design Governance (`no-ai-slop` + `caveman`)

1. **Zero AI Slop:** No generic floating robot mascots, no macOS traffic-light dots, no arbitrary multi-color rainbow gradients, no decorative filler.
2. **High Concrete Density:** Use real technical data (tokens, retention %, latencies, real subscriber counts).
3. **9:16 Mobile Safe Bounds:**
   - Top clearance: 180px (clear of handles, captions docked at $Y=145$).
   - Bottom clearance: 360px (clear of platform interaction docks, share buttons, descriptions).
4. **WCAG AAA Contrast:** White/cyan text on obsidian background (`#0A0C12`) with minimum contrast ratio 7:1.
5. **Deterministic Vector Geometry:** Never rely on system emoji fonts for icons (e.g. crowns, arrows, branding); render them as explicit vector shapes to avoid unrendered unicode boxes (`▯`).

---

## 3. Audio & Foley Synchronization

1. **Duration Constraint:** Exactly 150 frames @ 30.000 FPS (5.000s) or exact integer frame multiples for longer reels.
2. **Sync-Locked Transients:** Foley click/thud transients must align with the visual lock frame within $\pm 1$ frame ($< 33\text{ms}$).
3. **Loudness Standards:** EBU R128 integrated loudness normalized to **-14.0 LUFS** (Max True Peak -1.5 dBTP, LRA $\le 4.0\text{LU}$).

---

## 4. Production Codebase References

- **Core Reusable Engine:** [src/rendering/viral_motion_engine.py](file:///D:/AI%20Reel/ai-reels-studio/src/rendering/viral_motion_engine.py)
- **Engine Unit Tests:** [tests/test_viral_motion_engine.py](file:///D:/AI%20Reel/ai-reels-studio/tests/test_viral_motion_engine.py) (4/4 passing)
- **Demo Script:** [scripts/build_5s_cookin_code_demo.py](file:///D:/AI%20Reel/ai-reels-studio/scripts/build_5s_cookin_code_demo.py)
- **Master Proof Sheet:** [deliverables/demo-5s-skills/Phone_QA_CookinCode_Sheet.png](file:///D:/AI%20Reel/ai-reels-studio/deliverables/demo-5s-skills/Phone_QA_CookinCode_Sheet.png)
- **1080p Master Reel:** [deliverables/demo-5s-skills/Demo_5s_CookinCode_1080x1920.mp4](file:///D:/AI%20Reel/ai-reels-studio/deliverables/demo-5s-skills/Demo_5s_CookinCode_1080x1920.mp4)
