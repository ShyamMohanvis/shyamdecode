---
name: shyam-release-gate
description: "Evaluates 9-point production, SHYAM_WARM_RED_EDITORIAL_V2 visual QA, 45-55s pacing, caption lint, Golden IST distribution timing, and Cloudflare Comment-to-DM Worker verification before releasing any @shyam.decode Reel."
---

# Shyam Release Gate: End-to-End Governance (`@shyam.decode`)

Final gatekeeper before any **`@shyam.decode`** Reel, carousel, or resource kit advances to release. Combines technical verification (`ffprobe`, `3×3` contact sheet), brand standards (`SHYAM_WARM_RED_EDITORIAL_V2`), Kallaway funnel checks, IST timing, and live Worker automation.

---

## 1. Six-Stage Production Lifecycle (Zero Skipped Gates)

`[A: Script & 3-Part Hook]` → `[B: Viraj Audio & Beat Map]` → `[C: Storyboard / Diagram Assets]` → `[D: Sample QA Stills]` → `[E: Full Master Render & 3×3 Sheet]` → `[F: Package, Worker & Release]`

1. **Technical QA != Creative Approval:** Clean `ffprobe` / tests never override user script-approval or publish approval gates.
2. **No Autonomous Public Uploads:** Never upload or hit publish APIs without explicit user confirmation.
3. **Unified Handle Lock:** **`@shyam.decode`** everywhere (on-screen watermark, captions, Worker, YouTube metadata) — zero `@shyamdecoded`, zero `Shyam.Decoded`, zero unavailable `shyamdecode.com` URLs.

---

## 2. Comprehensive 10-Point Release Gate Matrix

| Gate | Hard Requirement | Verification Evidence |
|---|---|---|
| **1. Runtime Lock** | **Strictly `45.0s – 55.0s`** (`1,350–1,650` frames @ `30 FPS CFR`) | `ffprobe` duration + `nb_frames` |
| **2. Script & Modern Arc** | Starts at `70/100`, `8–12s` mini-peaks, Kallaway 3-Part Hook, zero AI slop, Source Ledger `100%` | Script doc + verified citations |
| **3. Brand & Plates** | `SHYAM_WARM_RED_EDITORIAL_V2` (`#ECD794` / `#AE0805` / `#240806`), ZERO dark cyber grids, ZERO ghost words | Visual inspection of `contact_sheet.png` |
| **4. Diagrams & Minimalism** | `5–12` words on diagrams (`kallaway_diagrams.py`), zero `5+` line bullet slides, `>= 150px` empty gap below `Y=1340` | Direct pixel audit of 9 extracted stills |
| **5. Subtitles & Glyphs** | Latin Hinglish (`Segoe UI Bold` 32–36pt) inside `cy=1580` banner, `#EBAF1E` highlights, ZERO broken Devanagari, ZERO `[]` boxes | Extracted MP4 stills check |
| **6. Frame-0 `3:4` Cover Gate** | Hero title centered in `X=90..990, Y=300..1580`, zero `UNVERIFIED` / debug badges | `cover.png` / frame `0` inspection |
| **7. Master Audio** | Viraj (`1.08×–1.15×`), **`-15.0 LUFS` (`-16` to `-14`)**, Peak `<= -1.0 dBTP`, `AAC 48 kHz` | FFmpeg `ebur128` + `ffprobe` |
| **8. Caption Lint & Funnel** | `3–4` lines above `... more`, zero Markdown (`**`, `` ` ``, `---`), zero `Link in bio`, zero command spoilers, **`<= 5` hashtags**, `Follow @shyam.decode & comment "<KEYWORD>"` (`>= 3` chars) | `python .agents/skills/ig-caption/caption.py` = `READY` |
| **9. Resource Pack Real** | Every promised PDF / Markdown guide / prompt / URL actually exists, loads cleanly on mobile, zero exposed secrets | File check + HTTP verification |
| **10. Worker & IST Window** | Immediately upon publish: register on Cloudflare Worker (`@shyam.decode`, `Follow Gate ON`, `Active ON`, keywords `>= 3` chars + synonyms), sync `automations/resources.py`. Publish ONLY in Golden IST Windows (**Sat/Sun `01:30 PM`**, **Tue–Thu `06:15 PM`**, **Mon–Fri `12:45 PM`**; strict ban **`11:30 PM–07:00 AM IST`**). | Worker screenshot / manifest + IST timestamp |

---

## 3. Automated Verification Commands

```powershell
# Studio skill & lock integrity (from ai-reels-studio)
python -m unittest tests/test_skills_integrity.py -v
python tools/verify_cross_agent.py

# Caption linter & hook scorer (from workspace root or studio)
python .agents/skills/ig-caption/caption.py <caption_file>
python .agents/skills/ig-reel/hookscore.py --hook "<opening_hook>"
```

## Evidence checks

Record final MP4 path, `ffprobe` JSON summary, `contact_sheet.png` path inspected via `read_file`, caption linter `VERDICT`, deliverable pack paths, and mark `CREATIVE_REVIEW_REQUIRED` until explicit human sign-off for public posting.
