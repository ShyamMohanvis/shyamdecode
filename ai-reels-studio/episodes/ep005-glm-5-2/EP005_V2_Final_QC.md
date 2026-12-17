# EP005 V2 quality control

**Private production review. Publication BLOCKED.** The name identifies the requested V2 deliverable. Release requires approval of corrections to the locked claims and verification of guide delivery.

## Picture and dialogue checks

- 1080×1920, 30 fps, 1,335 frames, 44.50 seconds. Full FFmpeg decode, expected stream durations and black-frame inspection passed.
- The existing AAC mix was copied. The full decoded audio hash matches V1, preserving audio placement, SFX and peak behavior. No synthesis, remix or retiming. All 101 provider-aligned word strings match the locked script in order. The alignment confirms text and cue placement against source timings. Auditory word completeness, pronunciation, speech-to-picture perception and perceived SFX timing remain NOT VERIFIED through listening.
- The old renderer sent Devanagari to Segoe UI via Pillow without Indic support in this build and placed full sentences on one line. V2 uses complex libass shaping through HarfBuzz and Nirmala UI Bold. The actual encoder log confirms both and emitted no missing-glyph diagnostic. The decoded proof shows all 19 cues, including conjuncts and matras in तुम्हें, इसमें, सिर्फ and benchmarks में. Compared with the source strings at 360 px. Up to two lines, one warm accent, and clearance above the bottom overlay in the project safe-area model. Actual in-app overlays were not tested.
- Each scene midpoint was decoded at full size and inspected in the paired phone-width sheet. Sampled frames establish layout and the subtitle proof covers every cue. Continuous real-time playback remains unverified. The retained art and audio were processed in one picture render for the new burned captions.

## Timestamped review

| Time | Scene | Observed issue and disposition |
|---|---|---|
| 00:00.00 | Hook | Non-monotonic counter replaced by a monotonic rise that reaches 300,000,000 at frame 29 and holds. On-screen uncertainty qualifier exposes the unresolved claim. |
| 00:03.20 | Model comparison | Removed the loosely related legacy model cards. One large GLM 5.2 reveal takes their place. |
| 00:08.00 | Model hero | Existing animated badge kept. Exact parameter accounting remains open. |
| 00:09.33 | MoE | Existing routing graphics kept. Secondary labels remain small at phone width. See claims report for the exact count caveat. |
| 00:12.50 | License | Large MIT mark and model-weights scope. Hosted cost qualifier is visible. |
| 00:16.60 | Terminal | One readable documented launch command and its expected action. Fake authentication and quota result removed. Current narration names a route not verified by the official docs. |
| 00:21.60 | Access | Replaced unconditional credit-card and waitlist promises in the picture with a plan check. Dialogue flagged for approval. |
| 00:23.90 | Benchmark | Both numeric scores appear at entry. Bars animate together on a shared 100-point scale. |
| 00:29.10 | Gap | 0.7-point gap on one named metric. Spoken 0.1-point claim remains a release blocker. |
| 00:31.60 | Price | $200 labeled as Claude Max 20× per month. Metered Z.ai pricing is shown separately. |
| 00:34.20 | Comment | Removed simulated posting controls and invented automation details. The keyword has the visual focus. |
| 00:36.80 | Guide | Replaced simulated DM success with delivery pending. |
| 00:41.20 | Outro | Existing handle-only animation remains with captions off. |

The updated production entry point is build_production_v2.py. Run from the episode folder with Python, Pillow and FFmpeg with libass. The original V1 renderer supplies the inherited visual components. The V2 subtitles and source are separate from the locked original. This export has no creative or publication approval.
