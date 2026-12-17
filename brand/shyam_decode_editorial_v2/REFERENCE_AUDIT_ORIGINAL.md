# Reference forensic audit — observed video, not assumed style

## Source and limits

The uploaded file was examined directly via FFprobe and sampled frames at ~1-second intervals. Representative frames are packaged in `reference_stills/`. Exact original project/source files, font names, easing curves and animated layer structure are **not** available; where precise values are specified below, they are **production approximations**, not claimed properties of the original project.

**Measured source:** 1280x720, 30fps, H.264, duration of video stream 51.0 seconds (container ~51.18 seconds), audio AAC 44.1kHz stereo. Reference's graphic design is *landscape*. Target is a re-layout at vertical 1080x1920.

## Reference narrative / visual segmentation

| Approx. time | Frame observation | Repeatable motion language |
|---|---|---|
| 0–5s | Cream title card: small `CLAUDE SE`, huge red `REELS`, black `KAISE BANATE HAIN?`, floating app icon tile with red bracket corners, underlining and pill tags. | Word reveal, 2D/2.5D icon tile, bottom 3-stage `INTRO / STEPS / START` bar. |
| 5–11s | Full-bleed red contrast plate, huge cream words `GHANTON KI EDITING`; outlined secondary text, small clock widget at right. Faint giant background letters. | Hard palette switch; text appears in sequence; compact illustration instead of photoreal animation. |
| 11–14s | Return to warm textured cream, count `3` and `AASAAN STEPS`, compact two-step cards. | Giant numeral; pop-on rounded status tags. |
| 14–21s | `STEP 01`, `COMMENT KARO`, comment input bar; then `STUDIO KIT`, download/extract widgets. | One action per screen; typed-input, card entrance and filled pill micro-interactions. |
| 21–29s | `STEP 02`, Claude Code icon upper right, simplified terminal widget lower right, textual actions `PROJECT SETUP KARO` and `AUTO INSTALL`. | Repeated consistent instructional layout; type-highlight, simulated terminal progress. |
| 29–42s | `STEP 03` continuation, brief terminal; then cream checklist card; successive headlines `SCRIPT`, `AI VOICEOVER`, `VISUALS + ANIMATIONS`, `POORI REEL READY`. | Item-by-item checklist completion; rhythmic type reveals and subdued depth. |
| 42–48s | Deep red outro contrast plate with time widget and dramatic phrases; comment input. | Final tension beat: cream-on-red headlines, outline fill, understated objects. |
| 48–51s | Warm cream closing plate: large red `REEL`, black `BANANA`, red `SHURU KARO`, icon tile / small call-to-action pill. | Strong final typographic hierarchy; stable hold. |

### Background plate changes — measured via red-pixel proportion

Cream → red **~5.0s**; red → cream **~11.0s**; cream → red **~42.5s**; red → cream **~48.0s**. These are empirical values from sampled frames. Within plates, additional text/widget elements transition without full-screen cuts.

## Color sampling

Frame color clusters were estimated from 160x90 downsampled footage via k-means; their exact values fluctuate by lighting, compression and texture. These representative RGB hex values are grounded in those measurements:

- Cream field: `#EAD38F`, `#ECD794`, `#EDD898`, with highlight `#F2DEA3`, deeper shadow `#DABF82`.
- Red field: `#A50000` to `#B70000`; deep-shadow red `#930000`.
- Off-white UI/cream text: `#F8E6BF` / `#F8E8BF`.
- Dark near-black ink: observed clusters around `#1F0704`–`#2D0905`.
- Coral icon accent: observed near `#E5663E`–`#E76C43`.

These are **approximate sampling-derived candidates**, not original design tokens. The branded design tokens select stable representatives; see `02_BRAND_STYLE_BIBLE.md`.

## Typography, composition, depth — visible

- Dominant font looks like **extra-heavy geometric/grotesque uppercase sans serif**. Exact font identity cannot be established by looking at pixels. Use Inter Display Black / Archivo Black as close candidates subject to a frame comparison test.
- On landscape 1280x720, headline left edge often begins around x=75–90px (~6–7% canvas); eyebrow appears above; companion card/icon occupies the right third.
- Main headlines can exceed 100px height in source; supporting lines are much smaller.
- Strong red and dark ink text has a subtle bottom-right offset/drop shadow, creating a **paper-cut / offset printed** feel rather than glossy 3D.
- Cream UI cards are softly rounded with warm shadows. Icon tile is orange-coral on a light creamy raised square; corner-bracket red marks frame it.
- Bottom chapter bar is thin, made of three labeled tracks; the active track fills progressively.
- The soft cream background has extremely restrained wavy illumination, grain and occasional flecks. It is **not** a flat #FFFFED fill.

## Motion inference vs fact

**Directly visible:** sequential text build, UI card changes, progress bar changes, background plate cuts, status progression, typographic emphasis, content-dependent scene timing.

**Not directly recoverable:** underlying easing bezier curves, spring stiffness, original typefaces, per-layer keyframe coordinates, audio plugin chain. Values in the motion rulebook are reproducible suggestions and should be validated against the frame strips.

## Audio limit

The video contains AAC stereo audio, but no source stems or official subtitle/transcript were supplied. This kit does **not** claim to reproduce the video's exact voice, score, sample library or music, and does not replace Viraj's provided audio. It translates visible timing/rhythm into animation timing and retains the user's specified effects.
