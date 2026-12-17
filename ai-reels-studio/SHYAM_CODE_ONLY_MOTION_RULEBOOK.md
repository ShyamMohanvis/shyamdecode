# SHYAM.DECODE — CODE-ONLY MOTION & VIDEO QUALITY RULEBOOK

**Version:** 2.0 | **Reviewed:** 2026-11-22 | **Scope:** Shyam.Decode educational Reels and all future episodes  
**Document status:** Production policy; proposed defaults are not universal industry limits.  
**Source:** Supersedes and expands `SHYAM VIDEO QUALITY RULEBOOK v1.0`, retaining its narration, brand, fact-checking, repair and approval safeguards.

> **MASTER DIRECTIVE**  
> Make the explanation more intelligible, not the screen more animated. Every moving element must convey a specific editorial fact, causal relationship, state change or shift of attention. When motion adds nothing, use a clean static composition or a hard cut. The engine must render motion from code. Generic AI-style motion is a production defect.

## 0. Rules of authority and protected inputs

1. **Never** silently change approved narration words, approved voice identity, factual claims, product/tool identity, major concept, brand assets, finalized masters, publishing status, or account settings.
2. Technical repairs may proceed automatically if they preserve the meaning and source material. New creative directions, paid synthesis, changes to approved masters, and publication require authorization.
3. Treat script, voice, scene manifest, asset ledger, typography/color tokens, audio-edit decision list, and approved previous episode as **versioned inputs**. Store hashes or immutable references where practicable.
4. All creative decisions must be inspectable: scene purpose, intended viewer takeaway, visual evidence, moving object, motion cause, start/end state, timing, and visual hold.
5. **No automatic publishing.** A successful export, a passing linter, and a high creative score are distinct from human approval.
6. Use existing project architecture first. If Remotion is already installed, follow the Remotion adapter. For other code-rendered stacks, implement the same frame-deterministic contract without replacing the entire pipeline.

## 1. Code-only means what it says

**Allowed:**
- React/TypeScript + Remotion frame-rendered scenes; SVG shapes/paths, Canvas, WebGL where genuinely warranted; programmatic typography, diagrams and charts; FFmpeg-based edit/composite operations; deterministic Python/JS rendering with explicit timestamps.
- Screen recordings and genuine licensed product footage as *evidence*, edited and composited by code. Still screenshots and licensed photographs may appear when editorially justified.
- Easing/interpolation functions, frame-based path animation, masks and camera framing that are fully reproducible from the source repository.

**Disallowed without a separately approved exception:**
- AI-generated motion-video clips, text-to-video transitions, stock AI brain/network/glowing HUD loops, or AI-generated avatars used as substitute for factual software demonstration.
- Black-box image/video prompt calls inside the rendering pipeline.
- Manually assembled effects with no reproducible source, copied template packs, random transitions selected by an AI, or hand-authored keyframe clips standing in for code-defined primary motion.
- Animated CSS keyframes, CSS transitions, `requestAnimationFrame`, `setTimeout`, wall-clock timestamps or unseeded `Math.random()` to drive offline Remotion output. Use a deterministic per-frame equivalent instead.
- Rendering source screenshots of unverified software as if they were actual product output. Label mock-ups/concept art as such.

**Determinism invariant:** Given the same source/assets/configuration/frame number, output must be identical within documented rendering tolerances. Rendering a single frame in isolation must not require preceding frames to have played.

## 2. Motion must be storyboarded from meaning

Before implementing a scene, register these fields in the versioned `scene-manifest.json`:

| Field | Required meaning |
|---|---|
| `id`, `type` | Stable scene identity and visual mode |
| `claim` | Exactly what this scene is saying or demonstrating |
| `viewer_takeaway` | A single sentence the viewer should understand after it |
| `evidence` | Verified demo / conceptual diagram / comparison / text explanation |
| `subject_id` | Stable identity when a subject persists across scenes |
| `events[]` | Timed visual changes, linked to narration or semantic moment |
| `motion_justification` | Why motion (rather than a static shot or cut) is needed |
| `readable_hold_ms` | Time final state remains fully readable |
| `safe_zone_profile` | Device/platform layout validation profile |

For every motion event answer: **What changes? Why does it change now? What did the viewer learn?** If any answer is absent, remove the animation.

**Approved scene modes** (choose by information, not by variety quota):
1. `real_demo`: authentic product UI or recording, with precise focus and state changes.
2. `causal_diagram`: real inputs, transformations, outputs, data flow, architecture.
3. `before_after`: one consistent subject, direct comparison, stable coordinate system.
4. `editorial_type`: persuasive headline or claim, minimal movement, clear reading hold.
5. `code_walkthrough`: legible code edit, execution, output, before/after diff.
6. `static_evidence`: screen remains stable because movement would distract.

A scene need not contain an icon or decorative illustration; real evidence or well-set typography can be stronger.

## 3. Anti-slop rejection policy — hard creative gate

The following are **presumptively rejected** unless the shot's specific teaching purpose is documented and the result receives explicit editorial approval:

- Glowing purple/blue gradient background with a floating neon card.
- Orbiting icons, neural-network spheres, wandering particles, lens flare, random light streaks, faux holographic panels.
- Every headline entering via the same upward slide/fade.
- Card stacks bouncing in, springing UI widgets, identical staggered boxes in every scene.
- Arbitrary zooms, zoom-punch every two seconds, seamless transitions where a hard cut communicates better.
- Generic dashboard mockups, meaningless charts, fake command terminals, meaningless scrolling code, fictitious metrics.
- Infinite bobbing, ambient rotation, repeated pulses, unnecessary parallax, perpetual camera drift.
- Random glitch/distortion, chromatic aberration, motion blur on critical labels, excessive depth of field, giant 3D text without informational function.
- Pretend human cursor clicks, synthetic hand-pointer motions, bogus progress bars, AI-generated illustrations presented as product proof.
- “Everything moves at once” or “anything appears whenever narrator says a noun.”

**Creative test:** Replace a motion event with a hard cut/static hold. If clarity is the same or better, delete the motion. Do not optimize for a higher count of effects.

**Anti-repetition test:** Adjacent scenes may share a visual language but must not repeat an identical stock layout/effect merely for consistency. Repetition is allowed when it proves continuity (same process, same object, same comparison basis).

**Motion budget:** Default to **one primary moving idea at a time**. A supporting label may move with its subject. Stagger only when it communicates sequence, priority, or causality. No arbitrary motion quotas or arbitrary cut quotas.

## 4. Modern editorial motion grammar

Use motions based on narrative function:

| Intent | Preferred treatment | Avoid |
|---|---|---|
| Reveal key information | Clean crop/unmask, opacity or short directional reveal | Bounce, spinning text |
| Demonstrate causality | Move/transform the *same* identified entity along a readable path | Replacement object teleportation |
| Compare results | Stable split view, cross-highlight, matched position | Unrelated 3D transitions |
| Show an operation | Highlight exact input, action, resulting output | Random fake cursor movement |
| Explain code | Highlight a line/diff, execute, expose result | Continuous fake terminal typing |
| Change topic | Intentional cut, match cut, or justified camera reframe | Default swipe/zoom transition |
| Emphasize one phrase | Weight, underline, contrast, temporary focus | Karaoke-like flashes for all words |
| Conclude | Freeze a clean, legible result | Persistent decorative motion |

**Motion arc is conditional.** Use `anticipation → action → settle` for interactions that need physical cause-and-effect. For sharp editorial cuts and reveals, enter directly and hold. **Never force anticipation, bounce or overshoot on text.**

**Continuity:** Objects with the same `subject_id` retain identity, visual properties, direction and state. If `input → process → output` is illustrated as a transformation, keep one object/lineage throughout, not a new indistinguishable rectangle at each step.

**Staging:** Important elements must stop moving before their information needs to be read. Do not place an essential sentence on a moving object. Movement directs attention **toward** evidence and finishes before comprehension.

## 5. Easing tokens (house defaults, not universal standards)

Define the motion tokens centrally. The names are mandatory; the listed numeric values are adjustable through measured review rather than repeated local tweaks.

| Token | Default cubic Bézier | Editorial use |
|---|---|---|
| `enter` | `(0, 0, 0.3, 1)` | Quick entry / unmask; decelerate on arrival |
| `move` | `(0.2, 0, 0.38, 0.9)` | Object remains in frame, controlled relocation |
| `exit` | `(0.2, 0, 1, 0.9)` | Clean exit, accelerates away |
| `linear` | `(0, 0, 1, 1)` | Progress physically tied to measured data/time, NOT decorative object movement |

These intentionally use established productive-motion curves as a starting point; they are not a claim that one curve is ideal for every shot. Different visual functions get different curves.

**Springs:** Disabled by default for typography, main titles, charts, code and explanatory diagrams. A spring may be used for a genuinely tactile interaction (e.g., a switch or draggable control) if a non-spring version is less clear. The spring must be frame-driven, bounded, and usually **non-overshooting**. No rubber-band text; no generic bounce presets.

## 6. Duration and pacing tokens (initial editorial heuristics)

At any video FPS, convert milliseconds to integer frames with `round(ms * fps / 1000)`; measure the final motion at playback rate.

| Purpose | Starting range | Requirement |
|---|---:|---|
| `cut` | 0 ms | Default for most scene transitions |
| `micro` | 90–160 ms | Highlight, underline, tiny opacity shift |
| `short` | 160–260 ms | Short reveal, small object movement |
| `standard` | 260–420 ms | Diagram change, explanatory rearrangement |
| `major` | 420–650 ms | Large causal transformation only |
| `stagger` | 40–90 ms gap | Only when ordering has meaning |
| `hold` | Event-driven, not a fixed animation | Give sufficient reading and comprehension time |

**No hard maximum duration for narrative holds.** Long holds are correct for dense demonstrations or proof. Readable hold is not “dead air.” No forced transition every N seconds. Do not slow down intelligible narration purely to fit animations; prefer shorter movement and adequate static staging.

**Frame-precision:** At 30 FPS, 100 ms is about three frames. Avoid specifying 15 ms details that cannot be reliably seen at delivery FPS. Avoid massive overlap of multiple easing curves.

**Beat-to-voice alignment:** The motion is triggered by a semantic narration event (e.g., the word introducing the result), with logged offsets. It must not depend on detecting word boundaries at render time. Audio edits must remap these events.

## 7. Layout, hierarchy and typographic evidence

- Design the frame as a composition, **not** a dashboard wallpaper. One dominant focal point, supported by a title/caption only when useful.
- Prefer meaningful object scale over extra icons. A product screenshot is useless if the viewer cannot read the important part. Crop to the actual action.
- A scene may be *only* a headline, *only* a real demonstration, or *only* a result. Do not force every scene to have illustration + label + subtitle + logo.
- English editorial headlines by brand default; captions must reflect exact approved Hinglish speech (including intentional English technical terms). Preserve correct Devanagari shaping.
- Maximum two subtitle lines unless a phone-size test validates an exception. Do not flash isolated words or split phrases unnaturally. Keep caption anchor stable across a section and do not overlap essential objects.
- Working typography ranges for **1080×1920 masters**: major headline ~70–110 px; supporting title ~52–78 px; dense explanatory text ~42–56 px; captions ~46–64 px; code usually >=38–44 px when presented as the central demonstration. These are **review starting points, not rigid standards**. Test after downscaling to actual 360px phone width.
- Test the full *visible time* a text object is readable, not merely how long it exists in the component tree.
- No cropped glyphs, clipped descenders, overflowing Devanagari, horizontal scrolling of required code, or overlapping platform overlays.
- Do not move the primary title while it is being read. Highlight lines/fields in-place rather than translating an entire code block around the frame.
- Use actual font metrics with loaded assets before measuring layout. Preserve brand-approved typography instead of replacing it for visual novelty.

## 8. Platform composition and safe zones

**Default export profile** (subject to current destination requirements): 9:16, 1080×1920, 30 FPS, H.264 + AAC, constant frame rate and verified A/V synchronization. Higher FPS is acceptable if warranted and the full pipeline supports it; do not assume it automatically improves quality.

**Platform-overlay rule:** The actual publish-surface preview wins. The Reels app UI, caption length, placement, and device vary. Keep an editable safe-zone overlay and check at phone size.

As an **internal conservative fallback** (not a binding current Meta requirement), review important text against approximately 14% top / 35% bottom / 6% side clearance on 9:16, with additional right-edge protection for the action rail. Historical ad-guidance margins may not match all current organic Reel surfaces. Explicitly log the profile used; refresh its values when official UI/specs change.

At minimum render these previews: uncluttered master; Instagram/Facebook overlay mock preview; 360px-width phone; cover/feed/grid crops if used. Preview subtitles with realistic account-name/caption overlay, not only on a blank canvas.

The outro is **only** centered `@shyam.decode`, with approved left-to-right reveal, no ordinary captions, and silence until another outro sound signature is approved.

## 9. Visual evidence, diagrams and truthful product demonstrations

- Real product functionality should be shown with real captured UI/records whenever feasible. A conceptual re-creation must be labeled and should not mimic a genuine successful execution.
- Diagrams must preserve topology and semantic relationships from first frame to final frame. Lines terminate at true endpoints; arrows must mean something; state changes must correspond to a real explanation.
- Real screenshot typography must remain legible in the final render. Highlight or magnify only the exact button/output under discussion.
- Charts require real data or explicit `illustrative` labels; no invented growth graphs or benchmark claims.
- When showing code, reuse the **same** example's variables, input and output throughout; show actual changes rather than arbitrarily reformatted code.
- Prefer a well-composed 2D illustration to gratuitous 3D. Use perspective only when it clarifies spatial relationships.
- Avoid suggesting actual tool features/results if unverified. If narration has a potential misleading claim, escalate to `BLOCKED` without rewriting an approved line.

## 10. Code rendering rules

**Remotion implementation profile:**
1. Use `useCurrentFrame()`, `useVideoConfig()`, `interpolate()` and explicit `Easing`/pure easing utilities for all primary animation properties.
2. Per-frame output must be a pure function of frame, props, immutable assets and versioned config. Use deterministic seeded randomness **only** if randomization has an approved semantic purpose.
3. Use `Sequence`, `Series` or explicit start/end frame values for scene timing. Establish one global beat map and convert to scene-local coordinates once.
4. Never animate via CSS keyframes, CSS transition timers, component mount time, JavaScript wall-clock, network results or unseeded random values in an offline render.
5. Wait for fonts, images and video assets to load. Do not render fallback font and intended font in different frames.
6. Animate `transform` and `opacity` where practical. For SVG line reveals and clipping, use deterministic path/clip calculations. Layout animation may be needed for a diagram; measure performance and verify decoded output rather than dogmatically forbidding it.
7. Use `extrapolateLeft: 'clamp'`, `extrapolateRight: 'clamp'` for bounded editorial interpolation unless an explicit extension is intended. Keep object states within documented endpoints.
8. Use motion tokens; **do not sprinkle new bespoke bezier curves and magic milliseconds across episodes**.
9. Do not render at slower speed in review and assume it will look correct at native playback rate. Check both frame-by-frame and at 1×.
10. The first and last frames of scene segments are contractual. At a hard cut, objects may change; at a continuous transformation, their identities/positions must be compatible.

**Other rendering stacks:** Use the same conditions: timeline expressed in frames or sample-accurate timestamps; explicit easing, reproducible state, validated boundaries, consistent brand tokens, no untracked effects.

## 11. Narration, pauses and sound design (preserved from v1)

- Preserve untouched original provider audio. Never overwrite ElevenLabs source or replace the approved speaker.
- Run VAD/energy analysis and inspect cut boundaries before shortening technical silence. Keep speech onset/offset, consonants, breaths when needed, natural syntax, and intended pause emphasis.
- Initial pause heuristics: within phrase ~0–120 ms true silence; clause ~100–220 ms; sentence ~180–350 ms; major pivot ~250–450 ms. Investigate unexplained >500 ms, but do **not** treat these as mechanical limits. A readable result hold may need longer.
- Use audio edit decision lists and rebuild caption/visual event timing after cuts. Listen/check the words on both sides of every edit. No global silence auto-delete without join inspection, no speed-up/pitch-shift substitute, no clicky cuts.
- Do not use sound effects to create false perceptions of interactions or results. Every cue originates from a meaningful semantic event in the versioned timeline.
- Maintain separate dry voice, sound effects and final mix stems. Record cue IDs, licensed source, start/end time, mapping after audio edits, and no duplicate or overhanging cues in the silent outro.
- Initial narrated-social-video mastering goals: about −16 LUFS integrated, maximum −1 dBTP true peak, no clipping, intelligible speech. These are **house starting targets**, not universal platform compliance. Do not distort narration to meet a number; evaluate speech masking by listening.
- Audio meters do not verify voice identity, pronunciation, expressive delivery or sound realism; report `NOT_VERIFIED` if not listened to.

## 12. Color, type and brand restraint

- Respect versioned brand palette and font roles. Brand consistency is the *visual logic*, not dark purple on every single frame.
- Use color with a job: subject, state, comparison, warning, progress, outcome. Semantic accent must be consistent across scenes.
- Test actual contrast, shadow crush, highlight clipping, gradient banding, edge clarity and screenshot legibility. Avoid unnecessary gradients, bloom and decorative glows.
- Educational frames should be free from gratuitous watermark/logo placements. Keep approved handle in outro only, unless a separate brand specification requires otherwise.
- Compare each candidate with a *previously approved* master at phone size; don't use an unapproved generated sample as the stylistic authority.

## 13. Accessibility and visual safety

- No rapid flashing or high-contrast strobing. Design to satisfy applicable WCAG seizure-related guidance: never include more than three flashes within any one-second period, and avoid risky high-area saturated flashes.
- Avoid unnecessary whole-screen motion, sudden zooms, and sustained parallax. For interactive web previews, honor `prefers-reduced-motion`; this applies to the **interactive interface**, not to a pre-encoded video file that cannot react to OS settings.
- Where motion is information-bearing, ensure a static end state and clear accompanying text so meaning survives a pause, low frame rate or sound-off viewing.
- Review at 360px width and with sound muted. Do not label a video 'accessible' solely because captions are present.

## 14. Asset provenance and integrity

Before a source image, recording, SFX, music or font ships:

- Log original asset URL/page, author, license, commercial-use permission, modification permission, any attribution requirement, local file path, and SHA-256.
- Reject assets whose license or provenance cannot be verified; unresolved use is `BLOCKED` or explicitly replaced with original code-generated shapes.
- Do not quietly remove watermarks, authorship credit, or ownership identifiers. Do not label illustrative demos as real captures.
- Approved commercial content, screenshots and real demonstrations can be used as editorial evidence only under appropriate rights. Attribution alone is not always sufficient permission.

## 15. Mandatory inspection of **decoded output**

A scene is not reviewed until the exported MP4 (not only source code or preview canvas) has been decoded and checked.

Generate these evidence artifacts:

1. Contact sheet across the actual timeline (scene boundaries and meaningful beats).
2. For each important event: start, mid-action, completion, fully settled/held state.
3. Every cut: frames `−2`, `−1`, `0`, `+1`, `+2` relative to boundary where available.
4. Exact phone-width screenshots with UI overlay; visible text bounds; subtitle-overlay collision report.
5. Motion map of critical subject `x/y/scale/rotation/opacity` across frames, with warning for endpoint discontinuity.
6. Narration and effects waveform; silence edit decision list; audio/video drift report; LUFS and true peak.
7. Comparison with approved reference at corresponding narrative events (not just aligned clock timestamps).
8. Provenance and factual-claim ledger; motion lint report; author/editor verdicts.

**Automatable gates:** Invalid dimensions/FPS, missing/truncated streams, unexpected black frames, clipped subtitles, objects outside safe region, caption timestamp gaps, nonfinite transforms, illegal effect names, random timers, undeclared scene events, duplicate subject states, and missing source evidence are candidates for code checks. Treat results as flagged candidates until false positives are reviewed.

**Require human-equivalent visual/listening review:** Is the screen actually understandable? Is a hold long enough? Is motion distracting? Is a real demo credible? Does the narration sound human and natural? Does the piece look like repetitive AI slop? These CANNOT be proven by pixel tests or arbitrary numeric thresholds. If unavailable, mark `NOT_VERIFIED`.

## 16. QA priority, scoring and release gates

**Severity:**
- `P0` — wrong/misleading factual claim; missing or corrupted speech; invalid/unsafe flash; illegible essential information; broken output; unlicensed critical material; incorrect product result.
- `P1` — main causal motion is unclear; false-feeling demo; material continuity defect; clipped key text; strong AI-slop repetition; sync problem; obscured narration.
- `P2` — minor noncritical spacing, small inconsequential easing issue, cosmetic detail.

**Editorial review weights** (retain v1, score 0–5 with concrete evidence, not inferred from successful export):

| Area | Weight |
|---|---:|
| Explanatory clarity | 25% |
| Illustration/evidence and composition | 20% |
| Purposeful motion and pacing | 15% |
| Voice and sound clarity | 15% |
| Typography/mobile legibility | 10% |
| State/scene continuity | 10% |
| Color and visual finish | 5% |

**Release gate:** No unresolved P0 or P1; crucial explanatory scenes >=4/5 clarity; mobile readability >=4/5; weighted quality *target* >=4.2/5. These are editorial heuristics, not scientific predictors of reach or proof of human approval. Any category not checked is `NOT_VERIFIED`, never a fabricated pass.

The anti-slop gate is independently blocking: a technically perfect render can still fail because animation is generic, repetitive, inappropriate, or dishonest.

### Technical and approval state machine

- `TECHNICAL_PASS`: measurable checks passed; may still need creative review.
- `CREATIVE_REVIEW_REQUIRED`: technical output exists but editorial/listening approval pending.
- `BLOCKED`: P0/P1 remains, crucial factual/source risk, or essential checks fail.
- `USER_APPROVED`: creative owner explicitly approved a versioned candidate.
- `PUBLICATION_APPROVED`: separate, explicit publication authorization was provided.

**Never transition automatically from `TECHNICAL_PASS` to `USER_APPROVED` or `PUBLICATION_APPROVED`.** Approval binds to a specific artifact hash, not a filename that may later be overwritten.

## 17. Self-repair loop

**Inspect → diagnose → minimally repair → render affected section → decode → compare → regression-test.**

1. Identify actual defect time, scene ID, source location, severity and evidence frame/audio interval.
2. Fix within locked-input boundaries; do not redesign the whole episode for a simple defect.
3. Render/compare affected region and adjacent boundary frames. Re-evaluate subtitles, sound cues, object identity, safe zone and sync after every timeline edit.
4. Use up to **three automated passes per distinct defect**. An unresolved P0/P1 blocks the video; repeated attempts are not success.
5. Escalate only if the repair changes a locked script/voice/approved concept, requires paid work/permissions, cannot be made safely, or introduces a materially new creative direction.
6. Preserve a non-destructive previous candidate and clearly identify changed files; do not overwrite approved masters.

**The user should not have to spot obvious defects or perform machine-checkable tasks.** The agent must not claim a creative judgment was verified without reviewing the real output.

## 18. Production deliverables and permanent integration

Update the repository without replacing working subsystems:

```text
AGENTS.md                                    # brief mandatory pointer to this policy
SHYAM_CODE_ONLY_MOTION_RULEBOOK.md            # source of truth
config/brand.*                               # existing authoritative tokens
src/motion/                                   # frame-based motion tokens/primitives
src/scenes/                                   # narrative scenes
src/qa/                                       # existing or adapted inspection tools
production/scene-manifest.json                # scene/event metadata
production/asset-ledger.*                     # provenance and licenses
production/beat-map.*                         # audio/visual event alignment
reports/<candidate-hash>/                     # decoded QA evidence, approvals
```

Minimum reusable checks (reuse existing project utilities):
- `motion-lint`: reject forbidden timers/templates, missing intent/events, unexplained ambient motion, broken duration/identity contracts.
- `video-probe`: container/streams/dimensions/FPS/durations + audio metrics.
- `scene-extract`: actual frame/contact-sheet and boundary renders.
- `bounds-check`: text/layout/safe zone and overlap at phone size.
- `continuity-check`: persistent objects and edit-boundary inspection.
- `audio-edl-check`: speech preservation, silence edits, caption/visual cue retiming.
- `asset-audit`: source/license/attribution/hash.
- `regression`: compare new export with previously accepted scene outputs.

The supplied `tools/lint-motion.mjs` demonstrates **manifest-level preflight only**. It cannot see pixels, prove human aesthetic quality, identify legitimate asset rights on its own, or replace decoded-output QA.

## 19. Example of correct scene direction

**Topic:** An AI coding agent fixes a failing test.

**Rejected:** A glowing laptop icon flies in, an abstract brain spins, three colored cards bounce, and “AI MAGIC” flashes over meaningless code.

**Accepted:**
1. Hold a readable real/illustrative test failure (`AssertionError: expected 3, received 2`), with origin labeled.
2. Highlight the offending expression. If the code screenshot is real, keep the same code identity.
3. Change **only** the incorrect expression; use a short, precise highlight (no fake typing speed).
4. Cut/match to the result of running the same test. Show actual successful result if captured; otherwise label it `Conceptual illustration`.
5. Hold the outcome long enough to read, then transition to next topic with a clean cut.

The motion is not the hero. **The proof of what changed is the hero.**

## 20. Report format for every candidate

```yaml
candidate:
  file: path/to/output.mp4
  sha256: <hash>
  source_commit: <commit-or-source-hash>
  rules_version: "2.0"
  motion_manifest: production/scene-manifest.json
  frame_rate: 30
  audio_original_duration_sec: <actual>
  audio_edited_duration_sec: <actual>
  silence_edits: <count + timestamps>
  sentence_preservation: PASS|FAIL|NOT_VERIFIED
  caption_sync: PASS|FAIL|NOT_VERIFIED
  phone_preview: <file>
  contact_sheet: <file>
  cut_boundary_evidence: <directory>
  anti_slop_creative_review: PASS|FAIL|NOT_VERIFIED
  meaningful_motion_review: PASS|FAIL|NOT_VERIFIED
  subject_continuity: PASS|FAIL|NOT_VERIFIED
  factual_checks: PASS|FAIL|NOT_VERIFIED
  license_checks: PASS|FAIL|NOT_VERIFIED
  remaining_defects: [P0, P1, P2]
  scene_scores: <evidence-backed-rubric>
  changed_sources: [<paths>]
  technical_state: TECHNICAL_PASS|BLOCKED
  creative_state: CREATIVE_REVIEW_REQUIRED|USER_APPROVED
  publication_state: NOT_APPROVED|PUBLICATION_APPROVED
```

**Final operating rule:** Inspect and fix within authority. Do not export and declare victory. Do not create motion merely to make the screen busy. Do not lie about demonstrations. The best animation can be a still frame.

---

## 21. Sources behind the technical guidance

These are **references**, not a claim that external products endorse this house policy. Creative timing and anti-slop decisions above are **local editorial rules**, while deterministic rendering and accessibility are based on documented technical requirements:

1. Remotion — [Flickering / deterministic rendering](https://www.remotion.dev/docs/flickering); [interpolate](https://www.remotion.dev/docs/interpolate); [spring](https://www.remotion.dev/docs/spring); [deterministic random](https://www.remotion.dev/docs/random).
2. Chrome Developer — [Modern motion guidance](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion).
3. IBM Carbon — [Motion system, curves and semantic motion](https://www.carbondesignsystem.com/building-blocks/foundations/motion/overview).
4. W3C — [WCAG 2.2](https://www.w3.org/TR/WCAG22/) and [Animation from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions). These primarily govern web accessibility; their safety/design principles also inform video review, but a prerecorded video is not itself an interactive web interface.
5. Meta — [Instagram Reels creative guidance](https://www.facebook.com/business/ads-guide/update/video/instagram-reels/outcome-engagement), subject to version/placement. Historical margins should not be misrepresented as definitive current organic-Reel specs.
6. Apple — [Human Interface Guidelines: Motion](https://developer.apple.com/design/human-interface-guidelines/motion), as a high-level reference for purposeful motion and restraint.

**Review cadence:** Check official tool and publishing documentation whenever versions or platform rendering behavior change. Update the rulebook version and re-run regression checks when a token, timing heuristic, or safe-zone profile changes.
