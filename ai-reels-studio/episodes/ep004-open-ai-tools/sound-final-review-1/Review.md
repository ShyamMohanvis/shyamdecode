# EP002 sound review

**CREATIVE_REVIEW_REQUIRED. Publication remains blocked.** Compare A.mp4 and B.mp4 in the sibling sound-review-v3 directory with C.mp4 here. Each runs for 302 frames at 30 fps. All three measured −20.77 LUFS and −4.08 dBTP. Integrated levels match; perceived loudness and phone/headphone playback are NOT VERIFIED.

| Cue | Original / edited episode / excerpt frame (zero-based) | Visual evidence | B → C strongest contact after frame onset |
|---|---|---|---|
| Switch | 902 / 896 / 71 | Heading, code and rule change to JavaScript together at 2.3667 s. | 125.00 → 1.58 ms |
| Completed tests | 1060 / 1054 / 229 | Third row appears with −3, −6, −6 at 7.6333 s. | 5.42 → 1.35 ms |

The switch recording had a low-level lead-in that fooled the original onset threshold. Its strongest contact arrived almost four frames late during strong dialogue. C trims to the first substantial contact and retains the −18 dBFS peak. The second contact occurs during much quieter dialogue, followed by rapidly rising speech. C retains its −20 dBFS peak and fades the release across 215 ms to reduce overlap. The switch uses a 100 ms release. Both have 0.8 ms attack fades and zero-valued stem edges. The two recorded key presses correspond to changes in an editor; actual realism, audibility, consonant masking and perceptual click freedom remain NOT VERIFIED. Keep C as a private candidate; no listening evidence established a creative preference.

The separate mastering WAV uses +4 dB gain into a 4× oversampled, latency-compensated lookahead limiter with an 80 ms release. It measured −16.83 LUFS and −1.62 dBTP and retained the input sample count. The original voice and comparative mixes received no mastering. The trial has no independent listening endorsement.

Full decoded frame hashes match across A/B/C. A/V duration, count, codec, black-frame and true-peak checks passed. The source voice samples match the dry stem; subtracting C’s effects reconstructs the voice within float rounding. CC0 asset hashes checked against the preserved library. Duplicate insertion rejected. Source outro residue peaks below −160 dBFS. SFX are confined to this excerpt. Source hash inventory, decoded correlations, exact trims and measurements are in Checks.json. No old media overwritten.

Changed src/audio/sound_events.py and the existing sound_proof.py exporter to project each original action through the ordered cut list after computing the action frame. A cut which deletes the action suppresses its cue. Added sound_final_review.py and tests/test_sound_remapping.py. An internal nine-frame cut and a four-frame movement of the first visual action produced the expected four-frame movement of its sound while the other cue stayed fixed. All 24 project tests passed. Remapping supports this project’s cut-only, constant-frame-rate EDL; speed ramps and reordered shots require a different mapping.
