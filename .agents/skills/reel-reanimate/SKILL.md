---
name: reel-reanimate
description: Reverse-engineer, calibrate, and verify animations frame by frame into Reel Studio's pure TypeScript Canvas 2D engine. Use whenever creating or refining character locomotion, mudras, facial expressions, cloth dynamics, camera moves, or environmental physics (ocean waves, mist, divine auras). Derives mathematical motion specs (timing, easing, stagger, overshoot), compares activity curves, generates 3-column contact sheets (Reference | Render | Diff), and enforces strict code-only rendering invariants.
---

# Reel Studio Reanimate Skill (`reel-reanimate`)

## Purpose
Elevate Reel Studio's code-only Canvas 2D animations from subjective guesswork ("it looks about right") to mathematically verified, fluid, cinematic motion.

Adapted from the MIT-licensed `reanimate` framework by Niaz Morshed for Antigravity and Reel Studio's Windows / Node.js / Playwright / Python ecosystem.

---

## The 5-Stage Reanimate Pipeline

```
1. Scope & Reference  -->  2. Motion Spec (spec.md)  -->  3. Canvas 2D Implementation  -->  4. Render & Analyze  -->  5. Verify & Iterate
```

### Stage 1: Reference Capture & Ingestion
- Ingest reference footage (classical Indian dance, cinematic camera pushes, fluid mechanics, or character acting).
- Decompose into numbered PNG frames at standard production FPS (30 FPS default for Reel Studio vertical 9:16 reels).

### Stage 2: Derive the Motion Spec (`spec.md`)
Before writing code, define exact numbers:
- **Element / Bone / Layer:** E.g. `sudama.chest_bundle`, `krishna.right_arm`, `camera.zoom`, `ocean.foam_vortex`.
- **Property:** `translateY`, `scale`, `rotation_rad`, `opacity`, `concern`, `pEmbrace`.
- **From $\to$ To:** Start value $\to$ End value.
- **Timing:** Start $ms$, Duration $ms$, Stagger $ms$.
- **Easing:** Exact cubic-bezier family (e.g. `cubic-bezier(0.16, 1, 0.3, 1)` easeOutExpo) or spring physics (damping ratio $\zeta$, settle time $\omega_n$).

### Stage 3: Code-Only Canvas 2D Implementation
- Implement inside `src/renderer/` using pure vector Canvas 2D math.
- Integrate the deterministic Mulberry32 PRNG for all procedural effects (waves, clouds, sparkles) to guarantee 0 jitter across re-renders.
- Enforce strict runtime code-only assertions: `drawImageCount == 0`, `imgTagCount == 0`, `externalFetchCount == 0`.

### Stage 4: Render & Motion Analysis
- Render frames using Playwright headless Chromium.
- Run `motion_analyzer.py` on the output frames:
  - Computes the **Activity Curve** $A(k) = \frac{1}{WH} \sum |I_k - I_{k-1}|$.
  - Extracts the motion window: start frame, peak acceleration frame, and settle frame.
  - Fits easing curves and computes RMSE with `easing_calculator.py`.

### Stage 5: Comparative Verification & Iteration
- Generate 3-column comparative contact sheets (`[Reference | Render | Motion Diff]`).
- Check quantitative pass criteria:
  1. **Timing Error:** $\le 0.08s$ ($\le 2$ frames @ 30 FPS).
  2. **Easing RMSE:** $\le 0.05$ against target motion spec.
  3. **Code-Only Assertion:** 100% Vector Canvas 2D (zero raster images).
- Iterate (typically 2 to 4 rounds) by adjusting delay, duration, or easing parameters until all gates pass.

---

## Utility Tools

1. **Easing & Spring Calculator:**
   ```bash
   python scripts/animation_audit/easing_calculator.py --series "[[0,0],[100,12],[200,40],...]"
   ```
2. **Motion Velocity & Activity Curve Analyzer:**
   ```bash
   python scripts/animation_audit/motion_analyzer.py --frames renders/<episode>/frames --fps 30
   ```
3. **Comparative Contact Sheet Generator:**
   ```bash
   python scripts/animation_audit/comparative_contact_sheet.py --ref <ref_dir> --clone <render_dir> --out <report_dir>
   ```
