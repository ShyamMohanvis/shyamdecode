# Shyam Decoded / ANTIGEM — Reference-Matched Brand Style Bible

**Style codename:** WARM-RED EDITORIAL V1  
**Statement:** An authoritative, tactile explainer built from typography, chapter structure and miniature UI objects. Its restraint is its signature.

## 1. Core design principles

1. **Type is the hero.** Allocate more visual attention to 2–5 words than to 2–5 widgets.
2. **Cream is teaching; red is impact.** Reserve big red plates for hook/problem/CTA tension.
3. **Demonstrate one thing per beat.** A screenshot/action card does not compete with three decorative logos.
4. **Flat 2.5D, not synthetic cyber-3D.** Only tiny perspective, small shadows, clean shapes.
5. **Animated continuity.** Keep recurring eyebrow, object card, footer rail and baseline grid in consistent positions.
6. **Exact script stays exact.** Graphical restructuring may wrap text but not change any original words.

## 2. Locked palette and usage

| Token | HEX | Role |
|---|---|---|
| `cream.base` | `#ECD794` | Primary backdrop on teaching/instruction plates |
| `cream.light` | `#F2DEA3` | Subtle light sweep / gradient endpoint |
| `cream.surface` | `#F8E8BF` | Card background and red-plate text |
| `cream.shadow` | `#DABF82` | Background depth / warm cast shadow |
| `red.primary` | `#AE0805` | Headlines on cream, highlights and red plates |
| `red.deep` | `#930000` | Depth, contrast, red-plate vignette |
| `red.bright` | `#B70000` | Red-plate light gradient endpoint |
| `ink.dark` | `#240806` | Main text on cream, pill background |
| `coral.icon` | `#E76C43` | Accent inside featured tool/app icon tile |
| `paper.noise` | warm gray | Subtle grain at 2–4% alpha only |

**Distribution:** on cream shots ~80–90% cream, ~7–15% typography, ≤7% highlighted UI. On red contrast shots ~80–90% red, with cream text and one cream widget. Do **not** introduce cyan/violet/emerald/neon highlights unless a real screenshot contains them. Screen recording colors should not be brand-washed.

## 3. Typography

- **Hero:** Inter Display Black or Archivo Black, ALL CAPS. Compare to supplied reference frames; do not assert font identity. Recommended on vertical 1080: ~110–158 px, case dependent; allow 2–4 short lines.
- **Second line:** same heavy face, ~60–100 px; dark ink on cream, cream on red. Strong hierarchy by size/color.
- **Eyebrow:** Inter SemiBold, 24–34 px, uppercase, letter spacing 0.12–0.17em.
- **Tiny tags:** 17–24 px, heavy uppercase. Labels should not be read as primary claims.
- **Micro UI:** 24–32 px, medium/semibold; never rely on text <24px for primary information at 1080x1920.
- **Captions:** only if already part of approved workflow; place separately from display type. Show full words with speaker alignment, never paraphrase narration.
- **Hero shadow:** short dark/warm hard offset (2–5px y at 1080), very limited blur. Reference's text has offset/printed depth, not glowing neon.
- **Outlined alternate:** secondary terms can start in dark outline/faint fill then fill to red/cream as the word is spoken. Do not leave critical text outlined so thin it becomes unreadable.

## 4. 9:16 composition grid

**Canvas:** 1080×1920. Source was 1280×720. A crop is **not** acceptable; use vertical recomposition.

- Horizontal margin: 88–100px (~8–9%).
- Safe content region: x=90..960. Headline top region y=260..900; reusable UI object mid/lower region y=860..1370.
- Keep a floating rounded object/card to the right of text **only when it fits**; otherwise stack as text then object (main vertical layout).
- Eyebrow y=200..260 (adjust for social platform overlays). Never put key text in first 140px.
- Progress/chapter rail y≈1480..1535 (reserve bottom ~340px for Instagram interface/captions). This is an **adapted safe placement**, not reference's native landscape bottom position.
- Primary CTA should finish above y≈1530 and should not collide with lower-screen app chrome.
- Main text: no more than five short lines. Use natural line breaks; never shrink headline to fit in a tiny box.
- Use consistent left alignment for large type. Center alignment only for a deliberate isolated hero moment, not every scene.

## 5. Required recurring visual components

**A. Cream paper plate** — radial/soft wave background, subtle light rays, tiny grain. No blurry purple nebula, no dark glass card.

**B. Deep-red impact plate** — red gradient/vignette, enormous word watermark at ≤6–9% contrast, cream hero type. Keep one main illustration.

**C. Eyebrow / chapter pill** — tiny dark red/ink rounded label, off-white text, top-left.

**D. App icon tile** — raised cream square (radius ~22–32), orange/coral authentic app icon inset, delicate contact shadow; external four red corner brackets. Use only the true ANTIGEM logo if provided. If not provided, use a generic labeled glyph card, never counterfeit a third-party logo.

**E. Miniature UI widget** — download bar / terminal / comment input / quota selector / checklist. Cream rounded rectangle with soft warm shadow, clear text, simple progress/click feedback. Screenshots must be genuine where functionality is claimed.

**F. Three-stage progress rail** — `INTRO`, `STEPS`, `START` with three horizontal tracks, active segment fills; 9:16 location adjusted. Option to remove words if they are perceived as unwanted on-screen additions, keeping the three graphical tracks.

**G. Micro-motif** — simple circle/check/clock, muted icon. Avoid endless HUD scanning, lasers, fake social validation badges or full-time particle systems.

## 6. Layout states

1. **Typography-first:** eyebrow (small) → giant 2–3-line title → micro underline → one small icon/card.
2. **Demonstration:** eyebrow → 1–2-line promise/step → full-width UI card in lower-middle → progress rail.
3. **Contrast:** deep-red field → giant cream title + low-opacity background word → single clock/notification card.
4. **Final CTA:** bright red tension card → reset to cream closing plate, big comment phrase with minimal visual competition.

## 7. Sound and branding guardrails

Use the supplied Viraj recording and requested sound effects. Do not replace the voice with a soundalike. The reference video includes its own audio, but its identity cannot be inferred from stills. No artificial click or pop should cover spoken words. Leave third-party logos and marks in truthful demonstration contexts, not as Shyam Decoded ownership marks.

## 8. Explicit visual bans

No blue-only color grade; no glossy chrome spheres; no flying 3D smartphones; no constant spinning; no glitch storm; no animated laser HUD as decoration; no overstuffed screenshots; no generic stock footage; no auto-generated fake OAuth success; no tiny five-line UI cards; no persistent “viral” badge; no random emoji glyphs; no missing glyph tofu boxes.
