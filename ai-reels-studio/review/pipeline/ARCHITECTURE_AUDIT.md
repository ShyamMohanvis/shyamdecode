# Episode 001 architecture audit

## Recovery and verified sources

The pre-change recovery archive contains Python, config, tests, and root release assets. The source manifest records SHA-256, modification time, size, and path for the inspected source and asset inventory, including the narration takes, timing files, previews, and comparisons. Neither archive nor manifest includes environment credentials. [Recovery checkpoint](RECOVERY_CHECKPOINT.zip) · [Source manifest](SOURCE_MANIFEST.json)

| Evidence | Verified identity |
| --- | --- |
| Root publication MP4 | Current approved 48-second baseline. SHA-256 `12d25931a58b7e58e7832e49db2c99597f153cd2703cd1bb2c59c3236223105b`. Preserved. |
| V4 | `review/animatic_v4.mp4` is an animatic. The inventory also contains V4-labeled stills and proofs. No exact V4 publication master was identified. |
| V5 and V6 | `review/proof_of_style_v5.mp4` and `review/v6_minimal_brand_preview_17-22s.mp4` are preview evidence. Numbered variants under deliverables have their own lineage. |
| V7 | `review/V7_LogoVoice_FIXED_5s.mp4` is the frame-matched baseline at F510–F659. The original V7 proof and its QA files are retained separately. |
| Voice | Voice settings are in `config/voice.json`. The requested `config/voice_elevenlabs.json` is absent. The baseline is the normalized ElevenLabs Liam mix with final phrase cues. |

## Root causes and changes

The release scene dispatcher selected a new drawing function on each shot boundary. That let token position, count, camera, and the legacy 23.20s dock disagree with the proof-only 21.40s event. The nominal caption and brand boxes in the legacy layout audit also differed from the measured token-scene composition.

- The existing episode manifest still owns the shot schedule. `config/token_timeline.json` owns the absolute comparison, selection, travel, dock, continuation, repeat, and sound events. `timeline.py` derives immutable frame state from both configurations. The production renderer routes frames 510–884 through that state, including standalone renders. The original procedural components and outro remain available to other shots.
- The scene uses a fixed camera, shared token identity, and a persistent output rail. Candidates recede before flight. The continuation preserves the docked chip while the headline changes once to signal the result. The repeat beat starts from the same chip and count. The trial is intentionally restrained and still needs review for pacing and visual hierarchy.
- The captioned path uses final phrase timing by default. The anchor resolver measures glyph and shape boxes on each rendered scene state and tests three anchors against the four configured simulated UI profiles. The first iteration fell back to the lower candidate. In the second iteration, the upper candidates moved inside the side gutter and the upper-left candidate was selected for separation from the captions. See the matched and masked sheets.
- The canonical audio option uses absolute sample indices from the existing mastered voice mix. A quiet procedural cue uses the same dock frame as the picture. The renderer never calls the synthesis service. API phrase generation is opt-in and maintains a content-keyed cache and timing metadata.

## Integration risks and next gate

The proof modernizes the token sequence. Earlier shots, the transition into the answer scene at 29.50s, and the remainder of the episode still require review in the later animatic. Legacy per-shot implementations remain as historical code under the integrated dispatcher. The new watermark policy was verified for the integrated sequence only. The old episode-wide layout audit should not be used as evidence for the new composition. Fitted narration currently has phrase boundaries with per-shot duration metadata. Word-level times for this exact master are unverified.

The internal 21.00s transition and the 22.00s, 23.20s and 25.00s handoffs were checked directly. The frame at 25.00s is a still from the production path, outside the delivered eight-second MP4. No full animatic or publication render was made.

