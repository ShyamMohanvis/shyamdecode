# Motion, story and sound direction

## Select the profile (starting hypotheses, not release thresholds)
| Profile | Opening | Body | Payoff / close |
|---|---|---|---|
| Hands-on tutorial (35–45s) | 0–3s real result | 3–30s numbered exact actions with state changes and error fix if relevant | 30–45s result verification and one resource CTA |
| Reveal/suspense (45–55s) | 0–3s genuine mystery and stakes | 3–40s escalating evidence, short intermediate answers | full reveal, one CTA, no false suspense |
| Workflow showcase (35–45s) | 0–4s actual outputs | compare configurations, real run stages, platform-specific records | prove scope, narrow unsupported claims, offer blueprint |

Adjust to actual audio and reading time; existing QA Kit V2 policy wins (15–60s, 1080×1920/30fps default). No forced duration or number of cuts. A 2s low-change hold prompts review, not automatic failure. A proof, menu, prompt, result or accessible caption may need much longer.

## Three levels of attention
- Micro: small emphasis/cursor/highlight or content reveal when an actual word/action needs it. A starting test interval might be 0.7–1.2s, never a quota.
- Meso: scene/state changes around meaningful task units, often 2–5s. Use composition changes when the focus changes.
- Macro: goal/milestone changes often 5–12s, guided by actual story. Each should answer or advance a question.

## Animation component grammar (30fps starting defaults)
- Eyebrow 4–6 frames; headline reveal 5–8; supporting copy 6–9; card entrance 7–11; touch/highlight 3–5; progress reveal 10–21. Ease out on entry, ease in on exit; no elastic bounce on functional controls. Final hold 20–36 frames minimum *only if readable*; extend based on content/VO. Avoid simultaneous competing entrances and long pre-reveal blank areas. Respect user's motion guidance, including attention economy and accessibility.
- State sequence: real input → focus → state transition → result → hold until understood. A simulated UI is explicitly illustrative; do not count it as proof. Use actual screen captures/logs when available. Avoid fake commands, fake status badges, fabricated platform records.
- Compose with warm cream plate and deep red accent, use existing brand tokens/fonts/components, no ghost typography, no avatar. Avoid unnecessary repeated cards. Alternate actual full-screen UI, enlarged crop, split proof, annotated action and concise recap when warranted.
- Show important evidence within platform overlay-safe areas verified on mobile. Avoid relying on guessed universal pixel safe zones. Use actual platform previews or approved templates, review small text and crop edges. Captions remain <=17 CPS, <=2 lines, <=42 chars/line as QA V2 house defaults; apply actual policy if stricter. Verify rendered text against SRT and ASR, preserve meaningful Hinglish pronunciation and spelling. Romanized Hindi is not itself an error.
- Audio-first: use approved speech file, actual timestamps/ASR and bilingual review; preserve VO, do not rewrite without permission. Sync emphasis to natural spoken rhythm. Music/SFX from licensed or CC0 assets only; no distractive loops or loud repetitive hits. Existing QA V2 loudness/peak policy applies; listen on phone and check masking. Don't fabricate waveform or listening checks.

## Scene contract
Each scene: intent; time range; narration cue; meaningful event(s); evidence/illustration status; primary focus; read/hold requirement; exit condition; open/payoff loop IDs. Use progressive reveal only if viewer sees relevant content throughout. If static for readability, record rationale. The scene's exit must follow actual action/result and sufficient read time, not a fixed beat grid.

## Examples
- Weak: static CLI mock `/run --pages=2 --auto-publish` and decorative typing. Better: redacted actual run logs, actual rendered outputs and stage completion; if logs unavailable, label diagram as architecture and narrow narration.
- Weak: five hours saved without measurement. Better: actual timed run and method or omit number.
- Weak: full YouTube screenshot dimmed and cropped. Better: readable genuine confirmation excerpt, labeled scheduled rather than published.
- Weak: multiple spoken CTA promises. Better: one complete instruction, WORKFLOW only if fulfillment verified; otherwise remove promise or block release.
