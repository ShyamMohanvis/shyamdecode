# Blue reference study and original Shyam.Decoded style

## Source and review method

The sole reference for this study is `D:/AI Reel/reference/refrence video.mp4`, the workspace Reel matching the 2:26 brief. It runs 145.772 seconds and contains 4,372 video frames at 720 × 1280 and 30 FPS. SHA-256 `ccac38a5907a25510ad74f87092b476335503eecd6f92a470f2cc0ba347ebad9`. The earlier light-background analysis is superseded for this direction.

Every decoded frame was sampled at 90 × 160 for color and inter-frame motion, then evaluated through a 1.5-second overview and adjacent-frame strips around prominent changes. The annotated log separates editorial shots, internal graphic changes, and transition accents. Soft changes are marked as approximate. Large RGB change alone flagged exposure accents at 41.83s, 57.20s and 93.70s, which would inflate a hard-cut count. Eighteen strong change candidates alone missed quieter structural turns such as the evidence switch around 46.87s and the write-rate panel around 111.27s.

- [All 4,372 frame measurements](frame_metrics.csv) · [Shot and beat log with durations](shot_and_beat_log.csv) · [Strong change candidates](shot_candidates.csv)
- [Overview](overview.jpg) · [Boundary-frame pairs](boundaries.jpg) · [50ms audio envelope](audio_envelope.csv)

## What the reference does repeatedly

| Evidence | Technique and effect |
| --- | --- |
| 0–5s and 5–11.10s | The opening poses a concrete choice and accumulates options inside a stable frame. At 5s one large object takes over. The new visual answers why the opening question matters before smaller labels arrive. |
| 11.10–15.70s and 15.70–25.33s | The edit stages an apparent answer, rejects it, then replaces it with criteria. Red is consequential. A fixed layout can support several spoken beats by moving attention among its parts. |
| 25.33s, 59.00s, 77.63s, 99.83s | Recurrent stepped color wipes announce major sections. Each section starts with a simple focal composition before developing into worked examples. Reserve transition energy for an actual change of subject. |
| 30.40–35.10s and 35.10–42.53s | A data example and a checklist each explain a process through successive highlights, additions, and failure states. The meaning comes from the change inside the graphic. |
| 50.63–59.00s, 104.03–111.27s, 133.30s onward | Layered consequences, growing counts, and an accumulating summary reframe the same concept at different scales. The closing map brings earlier concepts back together. |

The annotated log contains 30 indexed beats or transition events, with a median interval of 4.70s and a range of 0.70–10.73s. Visible updates within a composition can arrive much faster. Thumbnail measurements are approximate. The worked-example object at 6.0s spans about 45% of width and 55% of height. The table layout at 33.0s uses about 90% of the width. The tracking-list block at 106.5s uses roughly 65–75% of width and about half the vertical field. This scale variation separates hero objects from supporting context. Heavy sans headings generally occupy the upper 10–20% of the visual field. Compact bottom phrases appear near the lower 85–92%, with a highlighted word as a reading cue. The opening adds a short contrasting slanted line. Font family was not inferred from the frames.

## Narration, pauses and sound

The mixed reference audio measures **−14.1 LUFS integrated**, **1.9 LU** loudness range and **−1.2 dBTP**. At 50ms resolution, median mono RMS was −15.8 dBFS and the 90th percentile was −10.0 dBFS. Interior low-level gaps found at −35 dBFS and a 0.20s minimum were about 0.20–0.30s, including intervals ending at 11.20, 30.47, 42.61 and 63.63s. The ending quiet interval measured 0.77s. These are mixed-signal gaps. They cannot distinguish breath, a bed underneath speech, or every off-mic pause.

The synchronized visible phrases show a question, clustered explanation, and short payoff or correction. Highlighted words and graphic reactions suggest where emphasis lands. The file has a mixed soundtrack. The envelope supports level and pause measurements but cannot independently identify effects, isolate a music bed, verify word-precise speech pacing, or establish pronunciation and WPM. Those details remain unverified and are not used as hard style requirements.

The mixed signal rises sharply around the rejection at 14.967s and the final confirmation at 144.033s. The strongest 50ms windows within ±150ms measure −5.1 and −4.9 dBFS RMS, compared with pre-event medians of −21.9 and −22.7 dBFS over the preceding 500–200ms. At the 41.833s brightness accent the same comparison is −12.1 versus −14.3 dBFS. These are useful candidates for an impact or emphasized syllable. The signal alone does not establish which source caused each peak.

## Original style system

1. **Show a causal change.** Open with an intelligible technical question or result. Turn one relationship into motion. End on the changed state. Use big objects for the causal step and hold the result before the next idea.
2. **Give blue a job.** Start with a dark ink/navy field. Use cooler muted blue for context, bright sky blue for a live connection, and neutral white for readable text. Keep red for error states. Avoid restyling the reference creator's graphics or repeating their colored chapter wipes.
3. **Keep the camera subordinate.** Maintain an anchored view during a cause-and-effect beat. Shift scale when the viewer needs to inspect a different relationship. Use stagger, opposition and a settled pose rather than ambient movement.
4. **Write for conversational Hinglish.** Use a self-contained question, a short explanatory phrase, and a clear verbal landing. Preserve terminology and intentional pauses. Give captions stable phrase timing and short lines with restrained emphasis. Use original narration and effects.
5. **Keep educational frames brand-free.** The outro alone contains the animated wordmark and exact handle.

## V8 renderer comparison

| Component | Change to evaluate after the proof |
| --- | --- |
| Episode timeline and audio scheduler | Keep deterministic frames, stable token IDs and one dock. Add semantic events for context activation, candidate withdrawal, causality and payoff. Continue scheduling audio on the same absolute frame source. |
| Token scene and layout | Replace the persistent card stack and bordered rail with a branching diagram and one moving hero token. Use open space for context. Vary scale across adjacent beats without losing object identity. |
| Captions | Retain approved phrase alignment. Trial an open caption zone, two short lines, and selective accent. Verify glyph contrast against the actual background. |
| Branding | Omit the current educational watermark path. Retain the existing animated outro when the episode is revised. |
| QA | Keep boundary, geometry, and audio tests. Add contact sheets for the first readable frame, the explanatory action, and the result hold. Review silent comprehension and actual listening before approving. |

## Five-second style proof

The proof is an original token-prediction diagram made in Python with the studio’s drawing and easing helpers. Context feeds a branching model diagram. The alternatives recede and one `AI` chip follows a continuous route into the reply. The result holds, with a quiet original docking tap. This is a separate style study. It uses the verified existing ElevenLabs Liam phrase from the mastered Episode 001 source, in original speech timing with a separate visual hold. No new ElevenLabs request or voice imitation was used.

Full FFmpeg decode passed. The proof contains 150 frames at 720 × 1280, H.264 and stereo AAC at 48 kHz, with exactly 5.000 seconds per stream. Audio measured −16.33 LUFS and −2.04 dBTP. The proof has no logo or handle. Human listening and creative approval remain pending. Episode 001 was left untouched.

[Five-second proof](ShyamDecoded_BlueEditorial_5s.mp4) · [Proof frames](proof_frames.png)

