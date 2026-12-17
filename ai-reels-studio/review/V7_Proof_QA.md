# V7 proof QA

**Status.** Technical checks passed. Visual review and playback approval are pending.

## Scope and timing

The five-second proof covers episode time 17.000 through 22.000s, end exclusive. It uses the existing Python/Pillow/FFmpeg renderer with a proof-only frame function. The episode source maps S05 to 14.0–17.5s, S06 to 17.5–21.0s, and S07 to 21.0–25.0s. The released renderer continues to use that mapping. V7 stages one continuous composition across the two internal cuts. It uses the existing Liam mix and final Hinglish phrase timings.

V6 is `v6_minimal_brand_preview_17-22s.mp4`. Both videos start at proof frame 0 and contain 150 frames at 30 FPS. The sheets label episode frame numbers, so proof frame 0 is F510. Quarter-second targets use the nearest encoded frame, rounding half-frame ties forward. The last available frame is F659 at 21.967s. The comparison also includes consecutive frames at the 17.50s and 21.00s boundaries and on either side of the dock.

## Defects and fixes

| Check | V6 observation | V7 fix and result |
| --- | --- | --- |
| Candidate readability | F510 starts with smaller orbiting words before the main candidates appear at F525. Later, the enlarged row encroaches on the second row. | Three large candidate rows are readable at F510. Comparison bars build during 18–19s and the illustrative label qualifies them. Secondary rows withdraw before the selected chip travels. |
| Focal point | The candidate outlines, percentages, and reply rail compete for attention. | The `AI` row starts with the strongest visual weight. The comparison resolves with a checkmark and cyan outline around 19.0s. Secondary emphasis recedes before flight. |
| Token continuity | The background and framing jump at F630 and the `AI` token reappears higher in the frame. | One chip and one motion path carry through F629–F630. Its center moves 19.43 design pixels between those frames along the existing trajectory. |
| Docking visibility | At F659 the rail still reads zero and `AI` is above its destination. | The destination stays visible throughout. At F642 (21.400s), the chip reaches the slot and the count changes to one. The result holds for the remaining 18 frames, or 0.60s. |
| Captions and watermark | V6 uses a stronger outlined caption plate and a small wordmark. | V7 keeps each full phrase on a fixed two-line plate and places `@shyamdecoded` high on the left as plain text. The sampled frames show clear separation from the token, heading, and reply rail. |
| Adjacent boundaries | Existing shot transitions change background and token geometry at 17.50s and 21.00s. | Compared F524–F525 and F628–F631 for both versions. V7 preserves the three-candidate composition across the first boundary and uninterrupted travel across the second. The approved master was also sampled immediately outside the proof and at its later dock. |

## Tests

- Decoded all 150 frames and both media streams without FFmpeg errors. The MP4 is 360 × 640, 30 FPS, H.264/yuv420p with 48 kHz stereo AAC. Both streams start at 0.000s and are exactly 5.000s long.
- Checked measured text and chip bounds across all 150 source frames. No glyph collisions were found. Captions and the watermark stay out of the chip path. The caption foreground and plate colors measure 16.65:1 contrast.
- Inspected the decoded contact sheet and matching V6/V7 pairs. Checked the selected chip trajectory, single dock, and final hold against the frame indices.
- Compared the decoded audio against 17.000–22.000s of the normalized Liam source. Correlation was 0.99984 with zero detected sample lag. The stereo proof measured −15.64 LUFS and −1.50 dBTP. The lead-in and inter-phrase pauses are present in the source. These tests check audio fidelity, timing, and headroom. Spoken intelligibility and pronunciation still need a listening review.
- Verified the approved MP4 SHA-256 was unchanged before and after the proof. No 48-second video was rendered.

## Unresolved before episode integration

- This proof is for standalone review. At 22.00s the approved episode still has an undocked token and a zero count. A direct insertion would rewind the action. If V7 is approved, the continuation must hold the docked one-token state from 22.00s through the master’s original 23.20s dock, then match into the established one-token reply before the 25.00s repeat beat. That continuation is outside this deliverable.
- The output phrase continues beyond 22.00s in the original narration. The five-second proof preserves the source timing and ends mid-phrase. Playback on a phone and creative approval remain pending.

