---
name: shyam-motion-director
description: "Autonomous motion director and reviewer for @shyam.decode under SHYAM_WARM_RED_EDITORIAL_V2. Enforces Modern Story Arc visual alternation, Diagram-Over-Bullets comprehension pacing, zero-teleportation seams, and 150px+ vertical subtitle clearance."
---

# Shyam Motion Director: Choreography & Visual Retention (`@shyam.decode`)

Oversees kinetic motion, alternating beat geometry, scene transitions, and readability across all **`@shyam.decode`** Reels rendered in `SHYAM_WARM_RED_EDITORIAL_V2` (`brand/shyam_decode_editorial_v2/02_MOTION_RULEBOOK.md`, `03_COMPONENT_LIBRARY_AND_LAYOUTS.md`, and `templates/kallaway_diagrams.py`).

---

## 1. Core Directives & Quality Invariants

1. **SHYAM_WARM_RED_EDITORIAL_V2 Plate Authority:**
   - Alternate cleanly between **Warm Cream (`#ECD794`)** plates for teaching/diagrams and **Saturated Deep Red (`#AE0805` / `#930000`)** plates for hooks, cost contrast, warnings, and CTAs.
   - Surface cards `#F8E8BF` with subtle `#D2B97D` warm contact shadows and `2–3px` Ink/Gold borders.
   - **Prohibited:** Dark cyber-navy grids (`#0A0F1A`), ghost background lettering (`ANTIGRAVITY`, `COMMENT`), random glow noise, and 5-line PowerPoint bullet cards.
2. **Alternating Beat Geometry (Kallaway Retention Rule):**
   - Never hold an identical bordered card layout across 4+ consecutive beats. Intentionally alternate across consecutive beats:
     `Hero Video / UI Proof` → `Editorial Diagram` → `Red Impact Contrast` → `Prompt Composer / Split Screen` → `Interactive Comment Simulator`.
3. **Diagram-Over-Bullets (`5–12` Words Max per Diagram):**
   - Prefer `brand/shyam_decode_editorial_v2/templates/kallaway_diagrams.py` (`RetentionComparisonCurve`, `ComprehensionMeterCard`, `BucketHubDiagram`, `DivergingHeadfakePaths`, `PromptInputMockupCard`) over multi-line bullet paragraphs.
4. **The 4-Beat Motion Mandate (`30 FPS` Quantized):**
   $$\mathbf{Anticipation\ (4\text{–}6f)} \longrightarrow \mathbf{Action\ (6\text{–}11f)} \longrightarrow \mathbf{Settle\ (4\text{–}8f)} \longrightarrow \mathbf{Readable\ Hold\ (\ge 24\text{–}36f)}$$
   - Headline ease `cubic-bezier(0.22, 1, 0.36, 1)`; card ease `cubic-bezier(0.16, 1, 0.3, 1)`; progress track linear/ease. No restless zoom > `1.03×` on reading holds.
5. **Strict Vertical Safe Grid (`1080×1920`) & Clearance Invariant:**
   - **Top Safe Margin:** `Y = 0..100` empty.
   - **Eyebrow / Headline:** `Y = 100..330` (on **Frame 0**, place hero cover title inside IG's **`3:4` safe box `X = 90..990, Y = 300..1580`**).
   - **Hero Visual / Diagram Zone:** Strictly bounded to `Y = 380..1340`.
   - **Mandatory Empty Clearance Gap:** `Y = 1340..1515` (`>= 150px` clear gap; ZERO pills touching card edges).
   - **Subtitle Banner (`cy = 1580`):** Width `960px`, height `76–126px`, radius `22px`, dark velvet pill holding tight `3–6` word Latin Hinglish chunks.
   - **Footer Navigation Rail:** `Y = 1750` + `@shyam.decode` watermark at `Y = 1785`; keep `Y = 1800..1920` empty.

---

## 2. Attention Handoff & Beat Peak Choreography

- **Peak Alignment (`8–12s` Rehooks):** Every time the narration triggers a Headfake pivot, stat reveal, or warning, shift plate palette (`Cream ↔ Red`), pop a green/red verification pill, or animate a curve node/gauge fill within `±1 frame` of the vocal stress word.
- **Zero-Teleportation & Font Offset Precision:** Center text inside pill badges using exact `draw.textbbox((0, 0), text, font)` ascent offsets `(bb[0]+bb[2])//2, (bb[1]+bb[3])//2` so display fonts like `Arial Black` never clip top/bottom pill borders.
- **Light/Dark Contrast Seams:** Wrap bright UI captures inside dark-ink or ivory-bordered rounded frames (`radius = 20–24px`) with `6–8f` smooth opacity settles so full-screen luminance jumps never strobe.

---

## 3. Systematic 6-Point Frame Inspection & Defect Repairs

Inspect every seam across: `t_{-1}` (outgoing), `t_0` (cut/plate flip), `t_1` (arrival), `t_peak` (mid curve/motion), `t_settle` (damping stop), `t_hold` (static reading lock).
- **Scale Popping:** Interpolate bounding boxes smoothly over `10–16f` (`easeOutCubic`) maintaining centroid alignment.
- **Ghost Typography:** Clear frame buffer completely between states and never add decorative faded background words.
- **Burned-In Source Subtitles Clashing:** If embedding external authentic Reel footage (e.g., `@pramaankatha`), crop source top headers / lower-third text cleanly before compositing so zero double-subtitles ever appear.
- **FFmpeg Subprocess Pipe Deadlock Prevention:** When piping raw frames into FFmpeg from Python, redirect FFmpeg `stderr` to a log file (never unread `stderr=subprocess.PIPE`) to prevent OS pipe buffer freezes mid-render.

## Evidence checks

Record start/end frame numbers, bbox coordinates (`Y_bottom <= 1340` verification), focal centroid continuity across transitions, and inspect both a decoded 3×3 contact sheet and `360px` mobile scale stills before release.
