# Episode 002 timing repair

**CREATIVE_REVIEW_REQUIRED · publication BLOCKED.** One timing repair pass on repair-review-v2/EP002_Creative_Repair_Animatic.mp4. Output is EP002_Pause_Repaired_Review.mp4. Reviewed the decoded comparison. Continuous listening and independent creative acceptance remain NOT VERIFIED.

| Words at join | Original cut in seconds [start,end) | Removed | Remaining aligned word gap |
|---|---|---:|---:|
| AI / एजेंट्स | 21.367–21.567 | 6 frames | 0.833 s |
| वाले / इस | 42.833–43.100 | 8 frames | 0.940 s |
| लिंक / इनको | 48.067–48.333 | 8 frames | 0.383 s |

The conservative edit only removed static-picture, near-silent intervals. Each removed frame and its adjacent audio guards peaked below −65 dBFS. At least 100 ms of aligned word clearance was required on each side. The remaining longer gaps contain less certain audio or insufficient margins. The quiet region around 19.5 s overlaps the aligned word पाओगे. The transition after हो has a protected section hold. The gap after थ्री did not qualify. The entire silent outro is intact.

## Regression

- Video 61.367 → 60.633 s. Narration asset duration mapped from 58.654 to 57.920 s. 540×960 at 30 fps. Existing editorial validator fully decoded both videos, checked geometry, black frames, audio presence and duration. All 1,819 retained YUV frames match the corresponding source pixel hashes.
- Every aligned word in every script paragraph retained its original duration and order. All 157 decoded word windows correlated with retained source PCM at 0.99984 or better. This includes both sides of every cut. No whole-track speed change. AAC listening track re-encoded. Pronunciation, natural breaths and perceptual click assessment remain NOT VERIFIED.
- Output −19.79 LUFS integrated, −2.98 dBTP. Below the approximate −16 LUFS target. Preserved source dynamics and peak headroom.
- Edited character timestamps and 14 English caption cues accompany the frame/sample edit list. Cue bounds, line counts, overlap and outro exclusion checked. Identity of every retained decoded picture covers caption position, glyphs, brand, color and transitions. Source English caption treatment follows this episode’s English-only screen direction. Individual source translation and semantic sync have not been independently re-approved.
- 23 existing tests passed. Reused src/overhaul/editorial/qa.py for decoding, boundary images, technical validation and comparison sheets. Reused actual renderer cue definitions. Permanent additions are SHYAM_VIDEO_QUALITY_RULEBOOK.md, its AGENTS.md instruction, src/qa/pauses.py, src/qa/regression.py and the episode review runner review_ep002_pauses.py. Future renderers must supply alignment and protected story holds; the rulebook is integrated via project instructions, not a universal render interceptor.

## Editorial evidence from retained frames

Provisional reviewer scores (0–5). Clarity / composition / mobile typography / finish. Motion, continuity throughout playback and voice delivery are NOT VERIFIED as editorial scores. No weighted overall score.

| Scene | Scores | Evidence |
|---|---|---|
| Hook | 3 / 3 / 3 / 4 | Three jobs share the frame; supporting type is small. |
| ChatDev | 4 / 3 / 3 / 4 | One day planner carries the example; stage labels are secondary and small. |
| CodeGeeX | 4 / 4 / 3 / 4 | Function identity is legible; the implementation is smaller. |
| DeepSeek | 4 / 4 / 4 / 4 | Scale headline and single-token routing have distinct focal points. |
| Guide | 4 / 3 / 3 / 4 | Checklist is recognizable; review qualifier is small. |
| Outro | 4 / 4 / 4 / 4 | Centered handle holds alone. |

No detected P0 transport or timing regressions. P1 publication blockers inherited from the locked content: blanket free-tool claim and unverified public PDF/comment-to-DM fulfillment. Hook clarity and secondary mobile typography fall below the rulebook target. P2 loudness is below the working target. Technical checks on the timing edit passed; no full creative or publication approval. Comparison and boundary sheets use decoded output.
