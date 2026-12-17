# Component Recipes — Build Once, Reuse Every Episode (Locked Standard)

All coordinates are production defaults for a **1080×1920** vertical canvas.

---

### 1. `PaperPlate` (Teaching / Explainer)
- Base color: Cream `#ECD794`.
- Procedural fine noise (2–3%), soft radial warm highlight toward top-left, Gaussian blur 0.5px.
- Static, minimal paper wave feel. 100% clean background with NO decorative ghost words.

### 2. `ImpactRedPlate` (Hook / Stakes / Warning / CTA)
- Base color: Deep Saturated Red `#AE0805`, subtle darkening `#930000` via radial vignette.
- Ivory `#F8E8BF` headline and contrast elements.
- 100% clean background: **STRICTLY NO ghost typography, faded lettering, or watermark-style overlays**.

### 3. `EditorialHeadline`
- Centered or left-aligned at `y_top = 160–180` inside active Reels beats, and centered strictly inside the **3:4 Profile Grid Cover Safe Box (`X = 90..990, Y = 300..1580`)** on Frame 0 / thumbnail covers so IG's `1080×1440` center crop never slices cover text.
- 1 to 2 heavy uppercase lines (`Arial Black`, 60–80pt).
- Primary Red or Dark Ink on cream; Ivory on red plates.
- Clean spacing: `line_height + 12px`, optional crisp underline at `curr_y + 4`.

### 4. `EyebrowPill`
- Centered at `cy = 110–120`.
- Rounded pill (`radius = h // 2`, pad_x = 24, pad_y = 10).
- Font: `Segoe UI Bold` (24pt uppercase).
- Content: Short category or step tag (e.g. `GOOGLE WORKSPACE AI` or `PRODUCTION COST CONTRAST`).

### 5. `CleanCanvasCard` (Tool Demonstration)
- For 9:16 vertical tool UI crops (e.g., Google Vids canvas with toolbar, product video, and timeline track).
- Centered at `cx = 540, cy = 850`, target dimensions: `w = 560, h = 940`.
- Drop shadow: `offset = 12px` in deep shadow tone.
- Border: 3px Ivory or Cream with radius 24px.
- Inner image resized to `w = 544, h = 924` with rounded corner mask (radius 18px).
- **Zero adjacent badges:** Never overlay secondary pills or gold banners that collide with card edges.

### 6. `DualComparisonBoxes` (Cost / Method Contrast)
- Dual side-by-side comparison cards centered at `cy = 850`.
- Width: `470px`, Height: `720px`. Left card at `bx0 = 60`, Right card at `rx0 = W - 60 - 470 = 550`.
- Left Card (Fail / Expensive): Dark/Ink border, header `TRADITIONAL SHOOT`, giant number `Rs 30k - 50k`, 3 clean bullet points, bottom pill `EXPENSIVE & SLOW`.
- Right Card (Win / AI): Red/Ivory border, header `GOOGLE AI ENGINE`, giant number `Rs 0 (FREE)`, 3 clean bullet points, bottom pill `100% FREE TO USE`.

### 7. `BeforeAfterSplitCard` (Transformation)
- Two side-by-side cards centered at `cy = 850`, `w = 470, h = 780`.
- Left: `RAW PHOTO (STILL)` with unmodified raw camera still.
- Right: `CINEMATIC AD (VIDEO)` with moving AI-generated clip.
- Center Badge: Pill centered at `(W // 2, cy)` with bold text `TRANSFORM`.

### 8. `SubtitleBanner` (Universal Latin Hinglish)
- Fixed position: Centered at `cx = 540, cy = 1580`.
- Dimensions: Width `960px`, Height `76px` (1 line) or `126px` (2 lines), rounded radius `22px`.
- Background: Dark Velvet `(25, 6, 6, 235)` with 2px Accent Gold `#EBAF1E` border on cream; Ivory border on red.
- Text: `Segoe UI Bold` (34pt).
  - Line 1: White / Ivory `(248, 232, 191)`.
  - Line 2: Vibrant Accent Gold `(235, 175, 30)`.
- **Zero collision guarantee:** Card bottoms at `Y <= 1340` provide `>170px` clearance above subtitle top at `Y = 1517`.

### 9. `InteractiveCommentCTA` (Automated Simulator)
- Centered at `cx = 540, cy = 820`, `w = 900, h = 640`.
- Top Comment Box: White pill input with avatar, animated typing `VIDEO|`, and `POST` button.
- Checklist below: 3 clean, spaced items detailing instant DM delivery.
- Bottom footer: Subtitle text with direct link reminder.

### 10. `ThreeStageRail` (Progress Navigation)
- Position: `rail_y = 1750`.
- Three equal tracks: `bar_w = 270, bar_h = 6, spacing = 30`.
- Progress dynamically calculated across narrative stages.
- Subtle branding: `@shyam.decode` at `Y = 1785` in 20pt monospace.

---

### 11. Kallaway Retention & Visual Diagram Primitives (`templates/kallaway_diagrams.py`)
All 5 diagram primitives render strictly inside `X = 60..1020, Y = 380..1340` (preserving `>= 175px` clear gap above `cy = 1580` captions), using `SHYAM_WARM_RED_EDITORIAL_V2` ink/cream/red/gold/green tokens with max **5–12 words** per diagram:
- **`RetentionComparisonCurve`**: Two clean X/Y charts contrasting a collapsing single-peak curve (`TRADITIONAL ❌`) against an animated multi-peak oscillating curve (`MODERN ARC ✓`).
- **`ComprehensionMeterCard`**: Left retention/output graph paired beside a vertical `UNDERSTANDING LEVEL` / `EFFICIENCY` heat gauge to show causal dropoff at `< 1s` glance.
- **`BucketHubDiagram`**: Single center hub icon/badge (`1 PROMPT` / `YOUR NICHE`) wired by clean Bezier curves to 3 distinct outcome/pillar buckets below (`3-2-1 Strategy` or `1 Workflow -> 3 Outputs`).
- **`DivergingHeadfakePaths`**: Origin node branching upward into two diverging curves: dashed Ink (`WHAT 90% DO`) vs bold Green/Red (`THE REAL WORKFLOW`).
- **`PromptInputMockupCard`**: Crisp ivory prompt input composer showing a short slash-command or variable phrase + interactive capability tag pills (`Analyze | Generate | Render`) without leaking private setup commands.
