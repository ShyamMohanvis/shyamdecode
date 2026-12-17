---
name: shyam-reference-motion
description: "Analyzes reference Reels (including @kallawaymarketing outliers) to extract structural retention pacing, visual metaphors, scale ratios, and transition timing, and translates them into original @shyam.decode SHYAM_WARM_RED_EDITORIAL_V2 motion without copying reference surfaces or branding."
---

# Shyam Reference Motion: Mechanism Extraction (`@shyam.decode`)

Read `brand/shyam_decode_editorial_v2/01_GLOBAL_BRAND_BIBLE.md`, `brand/shyam_decode_editorial_v2/02_MOTION_RULEBOOK.md`, [motion research notes](references/motion-research.md), and the [viral tech motion cookbook](references/viral-tech-motion-cookbook.md). **Mechanism, never surface copy.**

1. **Inspect Genuine Reference Signals:**
   - Decode supplied MP4s with FFprobe/FFmpeg into keyframes and `3×3` contact sheets, OR inspect live reference frames/screenshots via authorized browser sessions (`@kallawaymarketing`, Tech Iela, Naman Deshmukh, Beebom).
   - Measure opening `0–3s` visual hook geometry, subtitle word count per chunk, scene change frequency, diagram-vs-UI ratio, and mid-video rehook spacing (`8–12s` peaks). Explicitly separate observed frames from inferred pacing gaps.
2. **Extract the Transferable Mechanism (Discard Surface Chrome):**
   - Never copy another creator's dark dot-grid backgrounds, studio facecam, purple neon gradients, watermarked audio, or catchphrases.
   - Map their psychological & structural lever directly into **`SHYAM_WARM_RED_EDITORIAL_V2`** (`#ECD794` Warm Cream / `#AE0805` Deep Red / `#240806` Dark Ink):
     * **Oscillating Curve / Rehook Pacing (`Modern Story Arc`):** Map peak moments to Cream↔Red plate flips + animated curves in `templates/kallaway_diagrams.py`.
     * **Causal Visualization (`Comprehension Maxxing`):** Replace multi-line explanatory bullets with `RetentionComparisonCurve`, `ComprehensionMeterCard`, `BucketHubDiagram`, `DivergingHeadfakePaths`, or `PromptInputMockupCard` (`5–12` words max).
     * **Mixed-Weight Headline Tension:** Contrast bold geometric uppercase with crimson/gold highlight pills on the tension word.
     * **Full-Width / 9:16 Proof Interleaving:** Alternate clean diagram scenes with authentic edge-to-edge tool demos or vertical captures (cropping out any source burned-in titles/captions cleanly).
3. **Quantize Timing at `30 FPS`:**
   - Fast headline/eyebrow reveals (`4–8f`), card entrance (`7–11f` ease-out), spline/curve draws (`18–28f`), micro-feedback pills (`3–6f` locked within `±1f` of audio stress), and stable reading holds (`>= 24–36f`, `0.8–1.2s`) with zero continuous panning jitter.
4. **Enforce Grid, Safe Areas & Decoded Verification:**
   - Keep hero visuals inside `Y = 380..1340`, `>= 150px` empty clearance above `cy = 1580` Latin Hinglish subtitle pill banner, `Y = 1750` 3-stage rail + `@shyam.decode` watermark, and Frame-0 covers inside IG's `3:4` center crop (`X = 90..990, Y = 300..1580`).
   - Run automated unit checks (`python -m unittest tests/test_editorial.py -q` when rendering inside `ai-reels-studio`) AND inspect decoded `3×3` contact sheets + `360px` mobile previews.

## Evidence checks

Name the exact reference file/URL inspected, document the counterfactual load-bearing driver extracted, list any unobservable audio/timeline gaps, and verify that generated motion outputs zero overlapping badges, zero missing glyphs, and `100%` original Shyam Decode assets.
