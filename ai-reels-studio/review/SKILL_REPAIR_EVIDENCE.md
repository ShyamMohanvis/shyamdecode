# Shyam.Decoded skill repair evidence

## Baseline and scope

The project and five requested audit inputs exist. The enclosing Git repository has an unborn HEAD, and the studio and parent skill are untracked. The four edited source files were copied before editing to the local temporary backup named shyam-skill-baseline-d6f45ab6-66b2-46b6-be98-392eff330842. The existing audit CSVs and JSON were preserved. The before/after inventory of 361 media and config files matched by path, size and UTC modification time. A content-hash comparison of every protected asset was not performed.

## Test evidence

| Check | Before | After | Evidence | Status |
| --- | --- | --- | --- | --- |
| Top-level skill definitions | 3,482 | 3,482 | Same five legacy roots rescanned. Metadata field screening is separate from full YAML validation. | PASS |
| Missing top-level definitions | 10 | 10 | Classified below. | PASS |
| Reported broken references | 8 | 2 | Six workspace links now target official vendor docs. Two Codex-managed targets still absent. | FAIL |
| Studio collisions in legacy inventory | 32 | 32 | Definitions preserved. Expanded collision CSV includes Antigravity filesystem candidates. | PASS |
| Explicit studio routes for Shyam skills | 5 | 7 | AGENTS.md and route regression test. | PASS |
| Stored project folder hashes | 79/86 matched | 86/86 matched | Reused original folder hash algorithm. | PASS |
| Seven Shyam skills | 7 files | 7 CLI-listed | Actual agy /skills descriptions matched. Literal path and content-loading proof pending. | PASS |
| Manual activation | Unknown | Unknown | No trusted per-call skill load event was obtained. | NOT_VERIFIED |
| Automatic and negative activation | Unknown | Unknown | No trusted runtime trace was obtained. | NOT_VERIFIED |
| Offline tool smoke tests | 52-test baseline ran | 21 focused tests plus integrity CLI checks | Timeline, renderer, grade, sound remapping, distribution and growth fixtures. File-backed tests do not run an agent scenario. | PASS |
| Full Python regression | 52 passed | 54 passed twice | python -m unittest discover -s tests -q | PASS |
| New integrity tests | 0 | 2 passed | Local routes, reference paths, and exact lock hashes. | PASS |
| Preflight and TypeScript | Baseline passed | Both passed twice | npm run lint:motion scanned production/scene-manifest.json and src, 3 scenes, zero warnings/errors. npm run check passed. | PASS |
| Frontend lint | 6 baseline failures | 6 baseline failures | Unused variables/imports in KineticText.ts, UIComponents.ts and editorial_scenes.ts. Outside this skill repair. | FAIL |
| Protected files | 361 enumerated | 361 matching fingerprints | Path, length and UTC timestamps. | PASS |
| Protected content hashes | No complete before set | Unknown | Byte-for-byte identity was not measured for all assets. | NOT_VERIFIED |

## Discovery and collision evidence

Antigravity was running as a desktop process. The installed agy CLI completed its built-in /skills listing from the studio and returned 1,938 tab-delimited entries. All seven custom names were present with descriptions matching the studio files. The output did not provide physical paths or instruction-loading events. The discovery JSON and collision CSV expose candidate paths, hashes, exact description matches, and full-definition line similarity. Studio support-file hashes were checked through the lock suite. Other support files were inventoried only where inspected.

Official discovery places repository-personal configuration above workspace and personal-global sources, with Antigravity CLI legacy/shared folders taking additional precedence. Plugin names are namespaced. Files discovered under Codex or user .agents roots are filesystem candidates for this audit and cannot be inferred to be active in Antigravity. [Official Antigravity discovery rules](https://antigravity.google/docs/customization-discovery?tab=cli)

| Divergent skill | Observed CLI description and finding |
| --- | --- |
| animation-basics | General animation-principles and timing guidance. Exact physical winner unverified. |
| motion-canvas | Framework reference with generator/scene tooling. Exact physical winner unverified. |
| piv-implement | Studio-tailored implementation plan description. Exact physical winner unverified. |
| piv-plan-implementation | Studio-specific feature and pipeline planning description. Exact physical winner unverified. |
| piv-review-changes | Code-only and mobile-safe studio review description. Exact physical winner unverified. |
| piv-validate | Studio validation description naming TypeScript, distribution, audio and publishing gates. Exact physical winner unverified. |
| prime-codebase | Studio-tailored orientation description. Exact physical winner unverified. |
| threejs-animation | Broad Three.js/R3F description. Exact physical winner unverified. |

For the four PIV names and prime-codebase, the returned descriptions match the parent-workspace metadata and differ from the studio metadata parsed by the same helper. animation-basics matches the parent-workspace and user .agents descriptions. motion-canvas and threejs-animation each have multiple exact description matches. This is a visible catalog discrepancy for the first six names. It is not proof that the CLI loaded a particular path or skill body. The explicit paths in AGENTS.md are the studio routing safeguard. Author intent and the history behind other differences cannot be established from this checkout. Preserve alternative definitions and explicitly load the studio path for studio work when names collide.

## Missing top-level skill definitions

- User .agents docs is a supporting documentation directory.
- LibreOffice and security under both user roots contain nested skill collections.
- User .agents sendblue is a nested skill collection.
- User .codex linear contains plugin metadata. Its plugin activation was not verified.
- User .codex SPDD contains workflow documents.
- Both windows-privilege-escalation directories appear empty. Installation or disablement intent is unknown.

## Policy interactions

| Topic | Finding |
| --- | --- |
| 2x2 grid vs topic-driven layouts | Genuine conflict. The lock reads as universally mandatory. Brand and rulebook require subject-driven composition. User review needed to scope the grid rule. |
| Syllable precision | Unclear policy. A 100% claim is not supported by frame rate or provider word timing alone. Keep checked alignment and decoded cue verification. |
| Readable holds vs rapid pacing | Unclear as written. The locked 45-frame example and rulebook's event-driven holds differ. Keep approved compositions and document readability. |
| Captions | Valid exception for the silent, caption-free outro. Upper-third locked styling and brand lower-safe-zone captions are a separate documentation conflict. |
| Sound | Valid exception. Scene cue QA applies only to approved cues. Outro remains silent until its own sound is approved. |
| Silent proofs | Valid exception for art-direction review only. |
| Gate status | No issue. Actual approval is tied to the reviewed candidate and cannot come from automation. |
| Handle | Documentation inconsistency repaired in AGENTS.md. Working output uses @shyam.decode. |
| Manifest | The lint command checks the root test manifest. A production review must check the intended episode's own manifest as well. |
| Brand and continuity | No issue with preserving semantic object identity and original visuals. The composition and caption-placement conflicts above still require interpretation. |
| Voice config | AGENTS.md hardcoded 1.15x beside a 1.08x configuration. Removed duplicate numbers and deferred to approved config and episode gates. |

## Changes

- AGENTS.md adds the sound and visual routes and removes contradictory or stale shorthand about pause limits, voice speed, and handle.
- skills-lock.json refreshes seven changes from the previous Shyam documentation pass. No skill body changed in the studio.
- tests/test_skills_integrity.py verifies all folder hashes and the seven explicit routes and local reference paths.
- Parent .agents/skills/link-building/SKILL.md changes six dead documentation pointers to the corresponding vendors' official API references. The pointers were optional tool-selection guidance. No service was invoked.

