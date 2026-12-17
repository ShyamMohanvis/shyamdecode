# Cole skills in the Shyam.Decoded pipeline

## Starting from the right cut

The episode is titled Episode 002 although its folder is episodes/ep004-open-ai-tools. Its historical review.json describes an older script/storyboard. For this proof the source of speech is exact-transcript-review/script-exact.txt and its preserved provider alignment. Use quality-review-v3/edit-decisions.json and caption-cues.json for the edited global clock. sound-review-v3/A.mp4 is the dry CodeGeeX excerpt; its 302 frames correspond to edited global frames [825,1127). sound-final-review-1/Freeze.md identifies the protected Version C. Neither an older manifest nor a technical verdict can confer approval on a new cut.

## Where to work

| Concern | Owning source | Evidence |
|---|---|---|
| Artwork and timing | Episode-specific build_ep002_creative_repair_v2.py, shared src/overhaul/editorial/theme.py, scenes.py, grading.py and timeline.py | Decoded frames before, during and after the action; 360 px phone image |
| Segment export | src/overhaul/editorial/production.py encode; FFmpeg plus local Windows fonts | Decode count, dimensions, stream durations and content hashes |
| Speech | src/overhaul/editorial/speech.py; project config/voice.json and preserved episode narration directory | Request settings, locked text and decoded audio comparison |
| Safe editing and captions | src/qa/pauses.py, src/qa/regression.py and review_ep002_pauses.py | Sample/frame spans, retained words, caption frames and boundaries |
| Sound | src/audio/sound_events.py, sound_mix.py and the episode freeze record | EDL mapping, origin and hash of each licensed asset; C remains private |
| Export QA | src/overhaul/editorial/qa.py | validate, decoded_frames and sheet; supplement with actual visual review |
| Approval | Episode approvals, src/overhaul/editorial/timeline.py and src/distribution/qa.py | Version-specific approval, rights and evidence of resource delivery |

The legacy EP002 build and audio scripts have top-level rendering/writing behavior. Inspect their source before reuse. The project root has no Git metadata. Use the pinned upstream checkout for upstream provenance and file hashes for local comparisons.

## Choosing a workflow

Use prime-codebase to identify the owning renderer and current cut; piv-investigate-issue for evidence of a specific defect; piv-plan-implementation for the smallest repair and explicit invariants; piv-implement for the isolated edit; piv-validate for the real commands below; piv-review-changes to check the actual patch, control region and decoded result. Use rules-check-drift for stale project instructions and skills-create when authoring a new local skill. The source audit records the license, upstream revision, installed files and Codex adaptations.

Only load the Shyam skill that matches the work. The motion director owns how an object moves; visual QA owns what survives mobile playback; audio editor owns spoken intervals and caption timing; sound QA owns action-to-attack synchronization; release gate owns exact-version approvals and outstanding blockers. Each skill points to review/SHYAM_REPAIR_WORKFLOW.md. Existing creative and release skills remain available for broader production work.

## Local validation

Run from the project root.

```powershell
python -m unittest discover -s tests -v
python scripts/validate_cole_review.py
```

The first command exercises the shared renderer, timeline, grading, brand, distribution and remapping invariants. The second validates the specific before/after scene and writes machine-readable evidence. A visual-only change must preserve the exact dry dialogue, captions and event clock. A validated private proof still requires creative review and does not authorize rendering a publication master.

## Boundaries of the evidence

The exact transcript includes a blanket free-tool claim and a comment-to-DM resource promise. Prior episode QA records hardware/API qualifications and unverified delivery. This scene repair cannot resolve those release blockers. Matched picture regions, hashes and actual inspected frames can establish a localized improvement. They cannot establish speech naturalness, sound realism, full-episode pacing or detector coverage for arbitrary future scenes.
