# CodeGeeX scene repair

## Prime and diagnose

The current Episode 002 review is the edited timeline in quality-review-v3. The dry CodeGeeX excerpt in sound-review-v3/A.mp4 supplies the baseline. The earlier Quality_Report.md gave CodeGeeX mobile typography 3/5. Inspecting baseline frames 70 and 71 at 360 px showed why: the function name occupied the largest type twice while the executable line occupied a narrow strip below it. The old illustration used 84 design pixels for the repeated title and 42 for the implementation.

## Plan and implementation

Retain two versions of the same valid function. Give the executable line the largest type, align it across the language switch, and keep the declaration readable above it. One repair pass changed only the function illustration in the first 211 frames. Reusable episode drawing lives in codegeex_illustration.py. The normal build_ep002_creative_repair_v2.py renderer calls that drawing. render_cole_codegeex.py places the regenerated area on the decoded dry review picture and stream-copies existing audio. The result table, editorial captions and illustration qualifier continue from the existing cut. No episode-length export was required. The two semantic visual events and frozen sound C remain independent.

## Decoded observations at phone width

| State | Before return line | After return line |
|---|---|---|
| Python at local f70 | 135 × 15 visible pixels | 217 × 24 visible pixels |
| JavaScript at f71 | 144 × 18 visible pixels | 232 × 29 visible pixels |

Measured in 360 × 640 decoded RGB images at the operation row, selecting pixels with R+G > 300 and G > 120. The operation starts at x=57 in both repaired states. The JavaScript semicolon and closing brace remain visible, separated from the stable explanatory caption. The illustration is readable across the switch because the eye can stay on the operation while the declaration changes. Before_After.png includes f210 and f211 at the transition into the result table. A targeted full decode validated 302 frames, geometry, duration, sound presence and black frames. Exact retained pixel and audio regression results belong to the project validation report.

## Limits and review state

The long held composition and the existing smaller table annotation remain. This exercise addressed the code typography only. No assessment of Viraj pronunciation or the audibility of sound C was made. The dry segment is private review evidence; creative acceptance and publication approval remain pending.

## Reproduce

From the project root, with a fresh output directory:

    $env:PYTHONPATH=(Get-Location).Path
    python episodes/ep004-open-ai-tools/render_cole_codegeex.py --output episodes/ep004-open-ai-tools/cole-review-repeat

## Final verification

A second independent segment render reproduced all 302 decoded frames (determinism.json). The final validation.json records 25 passing tests, all 157 aligned source words, 14 remapped caption cues, and identical decoded dry narration. Negative controls rejected a one-frame unexpected object inside the edited area, muted narration, and an attempt to overwrite the release manifest. The proof-specific reference detects future pixel drift even within the allowed edit region.

During release-gate review the URL checker incorrectly rejected the official CodeGeeX Marketplace citation because its extension identity lives in the query string. The source-citation validator now recognizes that exact official URL format and still rejects added parameters. The guide URL policy remains separate. The blanket free-access claim, missing public guide and untested DM delivery remain release blockers.
