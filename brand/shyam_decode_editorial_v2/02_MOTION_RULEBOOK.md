# Permanent Motion Rulebook V2 — 30 FPS

**Source style:** type-led 2.5D editorial. **Authority:** voice > headline > one useful UI object > footer rail > paper texture. All timing values below are *new production defaults* inspired by observed reference, not reverse-engineered exact source curves.

## Timing (30 FPS, quantize durations to integer frames)

| Layer/event | Frames | Approx duration | Behavior |
| --- | ---: | ---: | --- |
| Top label/eyebrow | 4–6 | 133–200ms | rise 12–20px, alpha 0→1 |
| Main phrase/word | 5–8 | 167–267ms | vertical text mask from y+28; quick decel |
| Second line | 6–9 | 200–300ms | fade + rise 24px |
| Outline→solid highlight | 3–5 | 100–167ms | opacity/fill only; no tremble |
| Icon tile/card in | 7–11 | 233–367ms | scale .94→1, y+28→0; subtle contact shadow |
| Tap / checkbox | 3–5 | 100–167ms | settle once at actual word |
| Progress rail stage | 10–21 | 333–700ms | simple width animation |
| Thin underline | 6–13 | 200–433ms | left→right reveal after phrase |
| Contrast plate change | 0–4 | 0–133ms | hard cut/very short wipe |
| End card hold | 20–36 | 667–1200ms | no restless motion |

Use headline ease `cubic-bezier(.22,1,.36,1)`, UI card `.16,1,.3,1`, track `.4,0,.2,1` as approximations. No uncontrolled physics. Brief soft undershoot on UI taps only; no repeat bounces.

## Core choreography

1. **Beat boundary:** cut to cream/red plate on meaningful narration phrase (not at arbitrary clock tick).
2. **Eyebrow:** fast top-left reveal (if useful).
3. **Hero:** headline appears by COMPLETE word/phrase with 1–3-frame staggers; exact user script remains unchanged.
4. **One object:** a small illustrative, verified UI card OR clean diagram metaphor supports the exact phrase currently being spoken (**Comprehension Maxxing** — 5–12 words max on diagrams, zero 5-line bulleted slides).
5. **Micro-feedback:** underline/checkbar/click/curve-node reveal pops synchronously on the actual stress word.
6. **Hold:** wait at least ~0.4s on simple phrase and 0.7–1.2s on dense graphics (actual readable time varies).
7. **Reset & Alternate Geometry:** swap headline/card while retaining plate and chapter rail; on topic contrast use strong red/cream plate change. Alternate between **Hero Proof/Video**, **Data Diagram**, **Contrast Plate**, and **UI Mockup** so consecutive beats never repeat identical static card geometry.
8. **Modern Story Arc Cadence (Peak Every 8–12s):** Start at `70/100` tension on Frame 0 (zero intro greetings), spike early at `3–8s`, and place a **Headfake Contrast / Proof Rehook** every `8–12s` throughout the `45–55s` runtime (`Peak → Release → Peak → Release`).

**One attention target** at a time. Background wave mostly static. Permit 1–3% parallax only if necessary. Avoid camera move >1.03× overall. No continuous spinning/zooming, no whip pan every transition.

## Reusable animations

- Headline lower-mask `TextReveal(text, start_frame, duration_frames, linebreaks, color)`.
- Fill text `OutlinedWordFill(word, in_frame, ink_color, accent_color)` (ensure legible intermediate state).
- `PaperPlate(seed, texture_opacity=.02-.04)` or `RedPlate(ghost_text_opacity=.06-.09)`.
- `MiniUI(kind, source_asset, action_frame, data_verification)`; source UI is captured authentic, invented style frame must be labeled illustration.
- `ProgressRail(stage_index, sections=3)`; abstract tracks by default, use real chapter labels only if desired.
- `TransitionPlate(cut_or_shortwipe)`.
- `CaptionLine(full_source_words, verified_word_alignment)`; no summary or invented karaoke timings.

## Sound choreography

Respect provided SFX cues, mixing under the human voice. Use short UI ticks at real UI actions; impact whoosh only on contrast beats. No copyrighted source soundtrack or voice copied from the reference, no new or synthetic narration replacing approved voice. If no verified word-level alignment exists, manually time phrases and call them phrase-synchronized (not word-accurate).

## Motion accessibility checks

Do not strobe red/cream, repeat 3+ sharp flashes in 1 second, or animate every component together. Keep stable field long enough to comprehend content, and let final CTA hold. Check captions with social platform overlays.
