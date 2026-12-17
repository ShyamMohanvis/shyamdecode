# V8 pipeline QA

| Gate | Result |
| --- | --- |
| TECHNICAL_PASS | Verified for the two eight-second proof files. |
| GEOMETRY_PASS | Verified for the integrated range and specified continuation boundary under the configured masks and measured glyph bounds. |
| ARTISTIC_REVIEW | Frame sheets inspected. User visual review pending. |
| VOICE_REVIEW | Stream, alignment, and mastering measurements verified. Human listening pending. |
| USER_APPROVAL | Pending. Gate 4 has not started. |

## Frame evidence

| Episode frame | Defect, change, and finding |
| --- | --- |
| F510, F555, F578 | The prior beat had similarly weighted panels. V8 retains the accepted readable candidate lineup, quiets supporting rows after the comparison, and holds focus on the selected chip. Its composition inherits much of V7's card treatment. |
| F627–F631 | The earlier master reset composition at 21.00s. V8 keeps `reply-01` on a continuous trajectory with a fixed camera. The frame-matched sheet uses corrected V7 in its first column. |
| F641–F643 | The count changes once, at F642 (21.400s), as the chip settles into the slot. The output phrase remains in its original timing. |
| F659–F661 | The standalone V7 ended at 22.00s. V8 continues with the same identity, geometry and one-token count. |
| F695–F697 | The old master would dock at 23.20s. V8 already shows its settled reply at all three samples with zero state change. The added result heading helps explain the hold. |
| F749–F750 | The new cycle starts on F750 with the first token still in its original slot. F750 is a production-path still beyond the eight-second MP4. |
| F642 watermark trial | The first iteration found only a lower safe candidate, visually close to the captions. Rebalanced the upper anchors within the side gutter and tested again. Three candidates cleared the geometry checks. The upper-left mark at (340, 282) uses 45px design type, 15px at 360-wide and approximately 11px at 270-wide. It stays clear of the explanatory action and avoids a pill. Test masks are separate from the clean frame previews. |

[Matched frames](V7_V8_FRAME_COMPARISON.png) · [Brand placement and platform masks](BRAND_PLACEMENT_COMPARISON.png) · [Frame-indexed events](TIMELINE_EVENT_MAP.json)

## Tests and limits

- Both MP4s are 360 × 640, H.264/yuv420p, 30 FPS and 240 frames. The audible proof contains exactly eight seconds of 48 kHz stereo AAC. Both video streams fully decoded and their decoded RGB payloads matched byte for byte. The muted variant has no audio stream.
- Measured glyph bounds for all 240 proof frames and F750, with no glyph collisions or out-of-frame glyphs in that range. The watermark resolver checks all 375 integrated sequence frames against four simulated profiles.
- Ten Python tests passed. Tests cover stable identity, a single first dock, monotonic count, out-of-order deterministic rendering, and sample-identical PCM when the segment is partitioned at the dock.
- The master SHA-256 matches the recovery baseline. Caption timing is phrase-based. Decoded audio matched the scheduled mix at 0.99962 correlation and zero detected lag in the sampled speech window. The source has a quiet tail before the next spoken cue. Audition the phrase with the new dock cue on the intended playback devices.
- The continuation still has a substantial comprehension hold between the dock and repeat beat. Simulated UI clearance and decoded dimensions do not establish real-device readability or creative quality. Review the staging, hold, small type, and narration before any full animatic.

