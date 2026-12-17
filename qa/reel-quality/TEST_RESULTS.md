# V2 independent re-audit — executed validation

The original 17 tests passed, but negative testing/code inspection found gaps: two reports could omit the same mandatory gates, the policy hash was not checked against the actual policy, a same-file repair could be counted as improvement, saved reports lacked input/engine binding, equal-duration streams could start at different times, malformed SRT clocks and nonfinite/duplicate JSON were not rejected, and duplicate audience variants could be compared. V2 addresses these gaps. The final suite ran **39 tests, all passed**, including actual generated black/white/offset-audio MP4s, a corrupt file, wrong engine/policy/report/video pins, stale baseline replay, mock fresh-release acceptance, missing gates, contradictory metrics, missing caption/review hashes, same-video comparisons, invalid counts and missing audience provenance. `benchmarks/unit_tests.log` is the actual run log. The positive release-path unit test uses mocked reports; no real video with all evidence gates satisfied was available.

## Actual media replay
Both real EP011 exports were decoded twice in V2: once for independent audits and once by the fresh release command. These are local source videos already available from prior work; the media files are not bundled. No threshold changes were made to improve their measured performance. V2 policy version changes to 2.0.0.

| Metric | EP011 V15 baseline | Verified-review candidate |
|---|---:|---:|
| Frames | 810 | 810 |
| Black frames | 0 | 0 |
| Duration (s) | 27.0 | 27.0 |
| Major sampled changes | 11 | 18 |
| Low-change intervals | 77.36% | 60.38% |
| Integrated loudness (LUFS) | -15.55 | -15.55 |
| True peak (dBTP) | -0.97 | -0.97 |
| Encoded audio stream | identical | identical |
| Caption max CPS | unavailable | 16.842 |
| Caption policy violations | unavailable | 0 |

Both individual audits blocked (exit 2). Cached comparison and fresh-file release verification both correctly returned `PARTIAL_VERIFICATION_NOT_RELEASED` (exit 2); no gate regression identified, caption readability newly verified only. `benchmarks/EP011_fresh_release.json` contains both fresh reports and their comparison; `benchmarks/release_run.log` records exit code. The lower low-change ratio is a diagnostic, not an engagement result. Full creative/evidence gates remain UNKNOWN. EP018's transcript and eight-frame findings are bundled, but the local MP4 was not available for executable testing, and no repair render or actual user pipeline integration was performed. Audience tests are synthetic; no Instagram Insights or actual viewer experiment supplied. Default thresholds are chosen house standards. Release pins must be independently controlled; no self-issued report can authenticate a factual claim.
