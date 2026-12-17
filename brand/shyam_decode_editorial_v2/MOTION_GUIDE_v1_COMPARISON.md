# Motion Rulebook — Warm-Red Editorial V1

## Fundamental visual tempo

**The reference is a sequence of typographic slides with small animated diagrams**, not a hyperactive 3D montage. Keep the frame composition stable while content is revealed in 0.2–0.5s bursts. New idea every ~1–3 seconds, with occasional 0.5–1.0s pause for comprehension.

### Timing / easing tokens (practical approximations)

| Action | Duration | Motion | Notes |
|---|---:|---|---|
| Eyebrow reveal | 120–180 ms | 12–20px upward + opacity | Usually first |
| Hero word build | 170–260 ms per word | mask bottom→top; y+28→0 | Overshoot ≤2% |
| Red highlight/fill | 100–180 ms | outline→solid | Only when VO emphasizes |
| Second line entrance | 180–300 ms | y+24→0 + fade | 1–2 beat gap |
| UI/card entrance | 220–360 ms | y+28→0; scale .94→1 | No exaggerated spring |
| Card tap | 100–170 ms | scale 1→.97→1 | Hit only on actual tap |
| Progress bar advance | 350–700 ms | width growth | Reference footer progression |
| Small micro-underline | 200–420 ms | left→right scaleX | After headline |
| Icon tile reveal | 260–420 ms | scale .92→1 + shadow | Avoid rotations >3° |
| Plate change | 0–120 ms cut, or 180–260 ms simple wipe | Cream ↔ red | Cut on VO phrase/impact |
| Final hold | 450–900 ms | mostly stable | Allows CTA to be read |

**Easing suggestions (implementation targets, not source measurements):**
- Main text: cubic-bezier(0.22,1,0.36,1) (fast deceleration).
- Bars/underlines: cubic-bezier(0.4,0,0.2,1).
- Simple card y/opacity: cubic-bezier(0.16,1,0.3,1).
- Tap settle: critically damped / no visible wobble.

## Editor rules, ordered by priority

### 1. One emphasis at a time

If a headline is building, the icon tile may idle but must not bounce. If a form field is typed, do not animate the entire card simultaneously. **One primary subject per beat.**

### 2. Translate words into visual action

- Saying "comment" → highlight a comment field.
- Saying "download" → show compact download/progress widget.
- Saying "setup" → show small terminal/config card.
- Saying "5-Hour limit" → highlight that actual UI control; **do not invent auto-refresh if not present**.
- Saying "YouTube" → small video thumbnail/chapter card; no full-screen red phone wallpaper.

### 3. Layer priority

1) Voiceover-derived display type (foreground), 2) active UI card, 3) eyebrow/label, 4) footer progress rail, 5) textured background. The giant red watermark never outranks text.

### 4. Reference-style transition grammar

- Between related cream instructional frames: **keep background and footer**, swap text/card with short exit/entry. Use 4–8 frames of overlap.
- At contrast changes: **near-hard cut** cream ↔ red on voice emphasis; card/text can stagger after the cut.
- On scene end: empty some foreground layers, **do not fade whole frame to black**.
- Avoid zoom-whip/glitch transitions for every cut. The source relies on editorial plate shifts.

### 5. Camera policy

No sustained camera travel. Render near-static composition with 2–3% parallax at most. A small late 1.01× push can be used on one scene. No screen rotation, no roll, no 360° icons.

### 6. Kinetic type choreography (exact sequence)

1. Put eyebrow on screen.
2. Bring main text in by *word groups*, left-to-right and line-by-line.
3. Use color red only for the key word on cream; use cream for urgent words on red.
4. Reveal underline/tiny pill only after main phrase is readable.
5. Animate a single card/diagram as supporting proof.
6. Keep headline static for 0.3–0.8s as VO completes.
7. Replace foreground without disrupting background/footer.

### 7. Audio sync policy

- **VO is timing master**, not an afterthought. Time each type word/phrase to real speech alignment once timestamps available. In absence of word alignment, place at approximate beats and flag as unverified; do not claim exact karaoke.
- Never add new narration, remove silences in a way that cuts words, or time-stretch original speech without written approval.
- Use original requested digital whoosh/bass drop/typing clicks/tech chime/laser sweep/cinematic riser/notification chime. Mix under voice; avoid synthetic clutter.
- A1 and A2 sample rate mismatch must be handled by resampling the **mix**, not pitch-shifting Viraj.

### 8. Motion accessibility

- No rapid flashing red/cream alternation; refrain from >3 disruptive luminance flashes per second.
- Important headline hold ≥0.8s if possible; call-to-action hold ≥0.7s.
- Use contrast and text size instead of 6th decorative motion.

### 9. Source compatibility

Maintain same style in 9:16: palette, title weight, object cards, rhythm and footer, but recompose positioning to vertical. Do not crop the 16:9 reference or stretch objects. Adapt visual hierarchy, not geometry.

## Violations that trigger automatic rejection

Cyber-blue or neon palette returns; photoreal infinite 3D phone; text shoots from all sides; logos spin; screen UI can't be read; captions rewrite words; full-screen mockups claim authentication success; reference logo substituted for ANTIGEM; important text under the Reels caption/buttons; missing emojis/square glyph boxes; narration changed.
