# Independent encoded-video review

Reviewer must not simply restate plan. Record `episode`, `video_sha256`, `reviewer`, `review_date`, and rows with `check`, `status` PASS/FAIL/UNKNOWN, `start_seconds`, `end_seconds`, `observation`, `evidence_path`, `evidence_sha256`, `limitation`, `repair`. Evidence hashes bind artifacts but do not authenticate their meaning. If review cannot see frames or hear audio, do not assign PASS for dependent checks.

1. First 3 seconds: what is promised? Is output genuinely visible and scope accurate? Mute test: describe in one sentence without reading script.
2. At every beat: record the one new fact, action, or payoff. Can a viewer explain how input led to output? Compare actual visual action with actual speech; verify captions at cue boundaries.
3. Proof: check each number, absolute claim, tool availability, platform state, permission and resource. Separate real screen captures from diagrams, actual execution from plans, scheduled from published and delivered.
4. Motion: inspect encoded transitions, longest low-change intervals and busy intervals. Evaluate relevance, focus, reading time, and completion; intentional holds may pass. Do not reward arbitrary pixel changes. Inspect first/last frames, frame-by-frame around transitions/crops, mobile preview, no flash or inaccessible motion.
5. Audio: bilingual listening on phone, background masking, pronunciation, regenerate chunks only with approval, complete last sentence. Check ASR vs approved speech; confirm actual rendered cues. Numeric FFmpeg checks are separate.
6. End: resolve open loops before CTA. Verify actual comment keyword, follow behavior, DM receipt and resource access with authorized test cases. If CTA not deliverable, block or use a separately approved non-promise version. Never send live messages automatically.
7. Recall test (adult viewers): after a single viewing ask what problem, key step and result they remember; ask what was unclear. Record actual answers, sample size, recruiting method and limitations. No fake panel results.
8. Compare baseline and candidate blind where possible: same brief, content, evidence standard, audio if unchanged. Score each dimension separately (0 missing, 1 weak, 2 adequate, 3 strong, UNKNOWN unavailable). Scores are human judgments, never a release override. Report specific regressions even if total increases.
