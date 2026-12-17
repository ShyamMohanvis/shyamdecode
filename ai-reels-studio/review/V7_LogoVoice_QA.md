# V7 logo and voice QA

The original V7 motion, captions, timing, and audio were used for this five-second revision. The existing Python renderer redraws the proof with the original branding suppressed. The reusable `PersistentBrandMark` used by the isolated proof build measures the exact handle in the output font and picks one fixed anchor for the whole segment.

## Placement and frame review

- Evaluated upper left, upper right, lower left, lower right, and heading left against measured glyph and object bounds, token travel, the reply panel, captions, and project platform masks augmented with simulated side gutters and a Reels action strip. Applied 24 design pixels of clearance. Lower left passed all 150 frames. Each other tested anchor conflicted on all 150 frames.
- The selected design-space bounds are (160, 1571)–(485, 1608). The cyan text uses a 39px design font, equivalent to 13px at 360×640. It sits below the captions, away from the title and token motion. There is one mark, with steady size, position, and color.
- Reviewed frame-matched original, corrected, and diagnostic thumbnails at F510, F630, and F659. The right column of the comparison PNG is the separate diagnostic overlay with occupied bounds in amber and the mark in cyan. Diagnostic outlines are absent from the MP4.
- The encoder output contained all 150 frames. Compared every decoded frame against V7 outside the old and new watermark regions. The maximum per-frame mean absolute RGB difference was 0.187 levels out of 255. This comparison covers unrelated visible elements including captions and the docking action. The chip still crosses 21.00s continuously, docks at 21.40s, and holds for 0.60s.
- Both streams decoded without errors. The contact sheet uses nearest frames at quarter-second intervals and includes the last frame. The approved 48-second master hash matches the prior record, and its files were left in place.

## Open review

Simulated interface masks do not establish clearance on every phone or app version. Phone playback, pronunciation, and creative approval remain pending. This is a standalone proof. The approved episode still docks at 23.20s and needs its continuation aligned before this early dock can be inserted.

