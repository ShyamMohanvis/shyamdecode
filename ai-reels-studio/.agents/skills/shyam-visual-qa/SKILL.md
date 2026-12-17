---
name: shyam-visual-qa
description: "Inspects decoded @shyam.decode video frames and contact sheets for SHYAM_WARM_RED_EDITORIAL_V2 compliance, empty glyph boxes, Latin Hinglish subtitle clarity, 150px+ vertical clearance, 3:4 IG profile grid safe covers, and 360px mobile readability."
---

# Shyam Visual QA: Mobile Frame & Brand Inspection (`@shyam.decode`)

Ensures every rendered frame on **`@shyam.decode`** obeys **`SHYAM_WARM_RED_EDITORIAL_V2`**, zero overlap geometry, crisp Latin Hinglish captions, and mobile legibility at `360px` viewing width.

---

## 1. Vertical Grid & Platform Safe Zones (`1080×1920`, `30 FPS`)

```
+-----------------------------------------------------------+ Y = 0
|                 TOP SAFE MARGIN (100px)                   | <-- Clear of IG status/header
+-----------------------------------------------------------+ Y = 100
|             EYEBROW ZONE (Y = 100..145, cy=115)           |
+-----------------------------------------------------------+ Y = 150
|             HEADLINE ZONE (Y = 160..330)                  | <-- Omit above Y=300 on Frame-0 covers
+-----------------------------------------------------------+ Y = 380
|                                                           |
|       HERO VISUAL / DIAGRAM / CLEAN DEMO ZONE             | <-- Max Y_bottom <= 1340
|       (5-12 word diagrams or clean footage; NO walls!)    |
|                                                           |
+-----------------------------------------------------------+ Y = 1340
|     MANDATORY CLEARANCE GAP (Y = 1340..1515, >= 150px)    | <-- 100% EMPTY (no crossing badges!)
+-----------------------------------------------------------+ Y = 1517
|       SUBTITLE BANNER (cy = 1580, w=960, h=76..126)       | <-- Clean Latin Hinglish + #EBAF1E gold
+-----------------------------------------------------------+ Y = 1643
|       FOOTER PROGRESS RAIL (Y = 1750) + @shyam.decode     |
+-----------------------------------------------------------+ Y = 1800
|                 BOTTOM SAFE MARGIN (120px)                | <-- Clear of IG caption/buttons/audio
+-----------------------------------------------------------+ Y = 1920
```

- **Instagram `3:4` Profile Grid Cover Safe Gate (Frame 0):** Instagram center-crops `9:16` covers into `3:4` (`1080×1440`, trimming ~240px top and bottom). All Frame-0 cover titles and primary visuals MUST sit strictly inside **`X = 90..990, Y = 300..1580`**, with **ZERO `UNVERIFIED` or debug banners**.

---

## 2. Typography, Caption & Glyph Integrity Invariants

1. **Clean Latin Hinglish Subtitles (`cy = 1580`):**
   - Render subtitles in **`Segoe UI Bold` (`32–36pt`)** using punchy **Latin Hinglish** (`3–6` words per chunk, max `2` lines) inside a rounded dark velvet pill (`radius = 22`, `#EBAF1E` / `#F8E8BF` border) with `#EBAF1E` keyword highlights.
   - **No Raw Devanagari in Pillow Pipelines:** Without full HarfBuzz/Raqm shaping, raw Devanagari decomposes matras (`कयिा`, `लेकनि`) — hard FAIL if detected anywhere on video captions.
2. **Zero Empty Glyph Boxes / Missing Unicode:**
   - Standard Windows UI/Mono fonts often lack `✓`, `❌`, or emojis (`📷`, `🔥`), rendering ugly `[]` rectangular boxes ("Tofu"). Use crisp verified text tokens (`[OK]`, `[X]`, `[+]`) or draw crisp vector icons in Pillow — verify zero `[]` boxes on the `3×3` contact sheet!
3. **Zero Burned-In Double Subtitles / Old Titles:**
   - When integrating real external reels/screen captures (e.g., `@pramaankatha`), verify the source's top labels and lower-third burned-in subtitles are cropped or covered cleanly so no duplicate text stacks appear.
4. **Diagram Word Cap (`5–12` words):**
   - Flag cluttered `5+` line bulleted PowerPoint slides as creative defects; diagrams must read cleanly at `360px` width in `< 1 second`.

---

## 3. Palette, Background Purity & Strobe Rules (`SHYAM_WARM_RED_EDITORIAL_V2`)

- **Approved Plates Only:** Warm Cream (`#ECD794`), Cream Surface Cards (`#F8E8BF`), Shadow Tan (`#D2B97D`), Editorial Deep Red (`#AE0805` / `#930000`), Dark Ink (`#240806`), Accent Gold (`#EBAF1E`), Success Green (`#168A35`).
- **Deprecated Palette Ban:** Reject dark-navy cyber grids (`#0A0F1A` / `#17253E`) unless explicitly requested.
- **Background Purity (HARD FAIL):** Zero ghost typography, oversized faded background words (`ANTIGRAVITY`, `NO PC`, `COMMENT`), random starburst noise, or watermarked overlays.
- **Pill Bbox Centering:** Always inspect `Arial Black` pills (`draw_pill_centered`) to verify glyphs don't touch or clip top/bottom rounded pill strokes.

---

## 4. Mandatory `3×3` Contact Sheet & `360px` Verification

Before signing off ANY master render:
1. Extract 9 stills directly from the encoded final MP4 spanning all beats (`0%..95%`).
2. Composite `final/contact_sheet.png` and inspect actual rendered pixels with `read_file` at mobile scale (`360px` column width).
3. Verify ALL items:
   - [ ] `0` text collisions / `>= 150px` clear gap above `cy = 1580` subtitle banner.
   - [ ] `0` missing-glyph `[]` boxes, `0` pill-clipped letters, `0` decomposed Devanagari matras.
   - [ ] `0` ghost background words; `0` source video double subtitles.
   - [ ] Frame-0 cover fits inside `3:4` (`X: 90..990, Y: 300..1580`) with `@shyam.decode` consistent branding.
4. Cap automated layout repairs at 3 attempts before escalating to `CREATIVE_REVIEW_REQUIRED`.
