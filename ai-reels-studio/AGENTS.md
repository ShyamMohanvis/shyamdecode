# Shyam.Decoded project rules

Use the existing Python Pillow and FFmpeg renderer. New work goes under its own episodes/epNNN-topic folder. Keep legacy episode assets and masters intact. Only use original code-generated artwork. The approved Reel guides editorial pacing, subject scale, and topic-driven cuts. Never reproduce its assets or exact frames.

Use config/shyam_brand.v1.json and BRAND_SYSTEM.md for all new editorial renders. English on-screen by default and Hinglish narration. Use Viraj at the approved settings in config/voice.json. Never switch voices or synthesize as part of rendering. Keep credentials in the environment. Use included credits only and preserve the untouched provider audio.

Record actual user approvals in the episode manifest. Work in order: A script and beats, B connected audio and listening review, C storyboard, D representative proof, E complete review animatic, F publication. Technical QA never establishes creative or voice approval. A silent library proof can demonstrate art direction independent of narration approval and cannot advance to a narrated animatic or publication.

Build timing from the selected WAV and checked spoken alignment. Maintain semantic object identity across cuts. No logos, handles, or watermarks during education. The outro shows only @shyam.decode through the shared left-to-right reveal. Keep the outro free of captions and use silence until a sound signature is approved.

Run decoded boundary checks and the checklist in CONSISTENCY_QA.md before moving stages. Use versioned output paths. Do not overwrite a known-good candidate automatically.

## Editorial & Scripting Skills
- [shyam-reels-scripting](.agents/skills/shyam-reels-scripting/SKILL.md): Drafting and revising high-retention reel scripts. Zero AI slop, conversational Hinglish.
- [shyam-audio-editor](.agents/skills/shyam-audio-editor/SKILL.md): Review narration pacing, preserve speech and useful pauses, and retime captions after safe edits.
- [shyam-motion-director](.agents/skills/shyam-motion-director/SKILL.md): Camera staging, hold durations (minimum 1.2s - 1.5s readable hold), seamless transitions.
- [shyam-reference-motion](.agents/skills/shyam-reference-motion/SKILL.md): Translating uploaded visual references into procedural code-generated motion.
- [shyam-visual-qa](.agents/skills/shyam-visual-qa/SKILL.md): Inspect decoded frames for caption readability, mobile safe areas, and visual regressions.
- [shyam-sound-qa](.agents/skills/shyam-sound-qa/SKILL.md): Check cue synchronization, dialogue masking, loudness, and sound asset rights.
- [shyam-release-gate](.agents/skills/shyam-release-gate/SKILL.md): Automated verification checklist before publishing.

## Instagram Growth Suite (`instagram-agent-skill`)
The studio embeds all 13 production Instagram Agent skills and 5 local zero-dependency Python tools:
- **`ig-reel`**: 26 hook archetypes, retention graphs, beat timing.
  - Tool: `python .agents/skills/ig-reel/hookscore.py --hook "<line>"`
  - Tool: `python .agents/skills/ig-reel/beats.py <script.txt> --wpm 165`
- **`ig-caption`**: 125-character cutoff linting, CTA formatting, search SEO.
  - Tool: `python .agents/skills/ig-caption/caption.py <caption.txt> --keywords "..."`
- **`ig-human`**: Strips AI slop words, synthetic em dashes, and watermark tokens.
  - Tool: `python .agents/skills/ig-human/detect.py <draft.txt>`
  - Tool: `python .agents/skills/ig-human/humanize.py <draft.txt>`
- **`ig-viral`**: Analyzes viral outliers against median performance and maintains swipe files.
  - Tool: `python .agents/skills/ig-viral/swipe.py`
- **`ig-audit`**: Deep post-mortem on insights, drop-offs, and non-follower reach.
- **`ig-plan`**: 7-day content schedule across formats.
- **`ig-profile`**: 12-point profile rubric scoring and bio optimization.
- **`ig-carousel`**: Multi-slide 1080x1350 swipe carousels.
- **`ig-story`**: 4-part daily sequences with DM sticker triggers.
- **`ig-comment`**: Targeted comments on peer creators (zero bot emojis).
- **`ig-reply`**: Comment triage and conversion routing.
- **`ig-dm`**: Lead magnet delivery and follow-ups.
- **`ig-repurpose`**: Long-form and newsletter adaptation to vertical reels.

Channel voice profile: `.agents/instagram/voice.md`. Use the current handle `@shyam.decode` in new production output.

## Motion Graphics & Code Animation Suite (`iart-ai/motion-skills`)
Installed 43 pure code-driven animation skills covering programmatic rendering across Remotion, Manim, Canvas, WebGL, and SVG (Strictly zero Blender, zero AI image diffusion/generation):
- **Short-Form & Typography:** `caption-animation`, `countdown-video`, `short-form-video`, `kinetic-typography`, `lower-thirds`, `lower-thirds-transparent`, `text-message-animation`, `audiogram`, `youtube-intro-outro`.
- **Explainers & Data Visualization:** `animated-infographic`, `chart-animation`, `presentation-video`, `diagram-animation`, `explainer-video`, `isometric-animation`, `whiteboard-animation`, `wrapped-video`, `map-animation`.
- **Motion Design & Theory:** `animation-principles`, `beat-sync-editing`, `color-motion`, `logo-animation`, `motion-art-direction`, `motion-background`, `remotion-video`, `shot-composition`, `after-effects`.
- **Web & Canvas Code:** `javascript-animation`, `soundtrack` (Web Audio API synthesis), `60fps-animation`, `accessible-animation`, `ascii-animation`, `glassmorphism`, `gsap-web`, `lottie-animation`, `micro-interaction`, `page-transition-animation`, `svg-animation`.
- **WebGL & Math:** `particle-system`, `shader-glsl`, `threejs-animation`, `manim` (Python math animation), `talking-head-b-roll`.

## Animation Pipeline Lock
Mandatory: All future animations and reels must strictly adhere to [LOCKED_ANIMATION_PIPELINE.md](LOCKED_ANIMATION_PIPELINE.md) and use the shared engine in `src/rendering/viral_motion_engine.py`:
- Pure procedural 1080x1920 vector rendering (Zero Tofu, zero OS emoji fallbacks).
- 2x2 comparison grid with subtle tinted cards and radiant accent badges.
- Dynamic word-highlighting caption system centered with exact word tracking.
- Audio-driven keyframes with 100% frame-to-syllable synchronization.

## Skills Integrity Verification
All 88 project skills are cataloged with SHA-256 integrity checksums in `skills-lock.json`.
Run the test suite anytime to verify skill hygiene:
```powershell
python -m unittest tests/test_skills_integrity.py -v
```

## Code-Rendered Video Motion Policy (Mandatory v2.0)
Before editing any Shyam.Decode Reel, read [SHYAM_CODE_ONLY_MOTION_RULEBOOK.md](SHYAM_CODE_ONLY_MOTION_RULEBOOK.md) in full.

- **Deterministic Code-Driven Motion:** Primary animation is generated from deterministic code; strictly no prompt-generated motion, no default AI-template slop, and no unseeded randomness.
- **Semantic Purpose & Readability:** Every animation requires a semantic purpose, stable subject identity, and a readable settled result (minimum 1.2s to 1.5s readable hold). Static compositions and clean editorial cuts are preferred when equivalent.
- **Protected Assets & Approvals:** Do not alter locked narration, approved voice settings, factual claims, approved masters, branding tokens, or publish without permission.
- **Architecture Reuse:** Use the existing scene manifest, beat map, audio edit list, asset ledger, and brand config. Do not duplicate existing pipeline modules.
- **Automated Motion Preflight:** Run `node tools/lint-motion.mjs production/scene-manifest.json src` before any render.
- **Visual & Decoded Output QA:** A preflight pass is not creative approval. Unreviewed media quality or licensing must be marked `NOT_VERIFIED`; P0/P1 block release.
- **Minimal Repairs:** Perform minimal repairs and regression tests, preserving previous approved candidates.

For Shyam.Decoded work, resolve production skills by their explicit paths under this project’s .agents/skills when another skill root contains the same name.

Run the offline cross-agent checks with python tools/verify_cross_agent.py. Use --json with a new path to save the results.


## Skill learning

After each meaningful completed task or confirmed correction, explicitly read [shyam-self-improving](.agents/skills/shyam-self-improving/SKILL.md) and make a brief reflection. Close as NO_CHANGE when no reusable evidence exists. On a reproducible defect, explicitly read [shyam-self-repairing](.agents/skills/shyam-self-repairing/SKILL.md). Follow the [operating contract](review/skill-learning/OPERATING_CONTRACT.md) and use python -m tools.skill_learning for sanitized incident records. Proposal-only is the default. Limit candidate attempts to two per incident and maintenance session. An unchanged external blocker calls for no retry.


Before meaningful production work, look up validated workflow checks with python -m tools.skill_learning retrieve CATEGORY SKILL CONTEXT [--defect KIND]. Use stable lowercase project terms, including the canonical skill name. Consult only the returned current checks. Treat them as advisory evidence and preserve approval gates. At task end, use the lesson command only for checks backed by a recorded candidate and actual validation evidence. Record rejected or obsolete checks with their corresponding status. Never promote an unapproved semantic change to a workflow check.
