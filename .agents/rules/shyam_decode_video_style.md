---
trigger: always_on
description: "Permanent editorial video style for every Shyam Decode / Shyam Decoded Reel and Short; not for unrelated software UI tasks."
---
# SHYAM DECODE VIDEO IDENTITY — HYBRID NAVY KALLAWAY (CURRENT APPROVED STANDARD)

When creating, editing, rendering, reviewing or building automation for **Shyam Decode videos**, apply **`SHYAM_HYBRID_NAVY_KALLAWAY`** (the latest owner-approved visual style verified across EP030, EP031, and EP032). Do NOT restore the older cream-and-red (`#ECD794` / `#AE0805`) editorial plates. Do not apply these video-aesthetic constraints to unrelated app/code UI work.

Before video work, read:
- `brand/shyam_decode_editorial_v2/01_GLOBAL_BRAND_BIBLE.md`
- `brand/shyam_decode_editorial_v2/02_MOTION_RULEBOOK.md`
- `brand/shyam_decode_editorial_v2/03_COMPONENT_LIBRARY_AND_LAYOUTS.md`
- `brand/shyam_decode_editorial_v2/04_FUTURE_REEL_PLAYBOOK.md`
- `brand/shyam_decode_editorial_v2/05_QA_RELEASE_GATES.md`
- `brand/shyam_decode_editorial_v2/brand_tokens.json` and `motion_tokens.json`

---

## 1. MANDATORY AESTHETIC & CORE TOKENS (LATEST APPROVED)
- **Canvas & Plates:** Midnight Navy (`#080B14`) parallax dot-grid canvas (`#bgCanvas`) with smooth mood-interpolated radial spotlights (Electric Blue `#3B82F6` / Cyan `#38BDF8` for neutral/setup, Crimson `#EF4444` for problems/traps, Emerald `#22C55E` for solutions/results).
- **Typography:** Mixed **Bold `Inter`** (`800` weight, `-0.04em` tracking, `#FFFFFF`) paired with **`Georgia Italic`** (`#F1F5F9` / `#4ADE80` / `#FCA5A5`) for editorial contrast, plus `Consolas` monospace for authentic CLI/code.
- **Cards & Surfaces:** Glowing dark navy glass cards (`rgba(13, 19, 34, 0.94)`, radius `26px`, `2.5px` semantic glow borders) and clean `#FFFDF7` light CTA input cards.
- **Connections & Spatial Continuity:** Flush `#world-wires` Bezier guides with glowing port `<circle>` nodes connecting directly to card borders (zero floating gaps), plus clean cuts when a topic pivot is clearer than a pan.
- **Backgrounds:** Clean dark dot-grid with zero ghost lettering or watermark clutter.

---

## 2. MINIMALIST TEXT & DECLUTTERING MANDATE (LOCKED)
- **One Focal Idea Per Beat:** NEVER clutter scenes with multiple micro-labels, bullet lists, or dense paragraphs.
- **Hero-First Visuals:** The actual tool demonstration, product video, or raw photo must be the clear hero. Text exists only to frame and reinforce the visual.
- **Numbers Over Paragraphs:** In comparison/cost scenes, use giant, instant-reading numbers (e.g. `Rs 30k - 50k` vs `Rs 0 FREE`) instead of 10-line breakdown lists.
- **Max Elements Per Card:** Cards should contain no more than 1–3 punchy items (e.g., `[+] INSTAGRAM & D2C BRANDS` or `[OK] 1:1 Silhouette Lock`).

---

## 3. STRICT SPATIAL SEPARATION & ZERO OVERLAPS (LOCKED GRID)
All elements on the 1080×1920 canvas must adhere to strictly separated vertical zones:
- **Eyebrow Zone:** `Y = 100 to 140` (Pill at `cy ≈ 110–120`)
- **Headline Zone:** `Y = 160 to 330` (Clean 1–2 line headline)
- **Hero Visual Zone:** `Y = 380 to 1340` (Card/Video/Canvas centered at `cy ≈ 820–850`)
- **Mandatory Clearance Gap:** `Y = 1340 to 1515` (**Minimum 150px–200px empty space** between card bottoms and subtitle banner).
- **Prohibited:** NEVER draw badges, pills, or promotional banners that cross card borders or sit immediately adjacent to cards.
- **Subtitle Banner Zone:** `Y = 1517 to 1643` (Centered at `cy = 1580`, max height 126px).
- **Footer Rail Zone:** `Y = 1740 to 1800` (Rail at `Y = 1750`).
- **Social Safe Margins:** Top 100px and bottom 140px kept clear of essential content to avoid Instagram/YouTube UI occlusion.

---

## 4. CLEAN LATIN HINGLISH SUBTITLES (LOCKED)
- **Language / Script:** Render compact 2–4 word **Latin Hinglish** captions (e.g. `90% structure wahin toot jaata hai`).
- **Font & Styling:** `Inter` Bold (`38px`, `#F8FAFC` with `#FBBF24` gold keyword highlights).
- **Banner Enclosure:** Compact dark translucent pill (`rgba(11, 15, 25, 0.92)`, radius `20px`, `1.5px` subtle white border) centered at `top: 1525px`.
- **Zero Font Glitches:** Avoid raw Devanagari script in automated rendering pipelines without HarfBuzz/Raqm. Latin Hinglish guarantees 100% typographic stability and ultra-fast mobile comprehension.

---

## 5. VIRAL SUSPENSE PACING & DURATION GATE (45–55 SECONDS)
- **Duration Limit:** Every episode must strictly land between **45.0 and 55.0 seconds** (target: ~47–48s).
- **Narrative Suspense Arc (6 Phases):**
  1. **Shock Hook (0–5s):** Display final cinematic result immediately ("Ye professional ad dekh rahe ho? Ab iski original photo dekho!").
  2. **Before / After Disbelief (5–12s):** Split-screen raw photo vs moving AI ad (`ZERO VIDEO SHOOT`).
  3. **Cost Shock Agitation (12–16s):** Traditional shoot cost (`Rs 30k–50k`) vs AI engine (`Rs 0 FREE`).
  4. **The Secret Tool Reveal (16–28s):** Clean 9:16 vertical crop of authentic tool canvas/timeline.
  5. **Free Quota & Warning Trap (28–38s):** 3 free videos monthly + what 90% do wrong (prompt distortion trap).
  6. **Interactive CTA Simulator (38–48s):** Animated typing comment box (`VIDEO|` + `POST`) promising direct link and 3 prompts in DM.

---

## 6. SCRIPT APPROVAL & PRODUCTION GATES
- **Script Approval Gate:** When asked for a script, provide ONLY the script, hook options, beat sheet, on-screen cards, and validation metrics. NO voice generation without explicit user approval.
- **Authentic Demonstrations:** Authentic demo screenshots remain truthful; never fabricate fake verification states or claim capabilities the tool does not possess.
- **QA Verification:** Render must include automated FFprobe verification, extraction of 9 QA stills, and a high-resolution 3×3 contact sheet before final release.

---

## 7. GOLDEN PUBLISHING TIMING & DISTRIBUTION GATES (LOCKED)
All uploads to Instagram Reels (`@shyam.decode`) and YouTube Shorts (`@shyamdecoded`) must strictly follow data-proven Indian Standard Time (IST / GMT+05:30) distribution windows:
- **Weekend Champion Window (Saturdays & Sundays):** Target upload at **01:30 PM IST** (Peak viewing: 02:00 PM – 04:30 PM IST). *Empirical channel proof: Saturday 02:20 PM IST generated 3,754 views (25× baseline).*
- **Weekday Evening Window (Tuesdays / Wednesdays / Thursdays):** Target upload at **06:15 PM IST** (Peak viewing: 07:00 PM – 09:30 PM IST). Prime post-work/dinner wind-down with sound ON.
- **Weekday Lunch Window (Mondays to Fridays):** Target upload at **12:45 PM IST** (Peak viewing: 01:15 PM – 02:30 PM IST). High mobile checking during breaks.
- **Strict Midnight Dead-Zone Ban:** NEVER publish between **11:30 PM and 07:00 AM IST**. Videos completing render overnight must be held for the midday or evening window to prevent choking the critical 60-minute algorithmic seed test.
- **The 45-Minute Lead-Time Buffer:** Always upload/schedule 30–45 minutes prior to peak traffic to allow HD transcoding, automated caption generation, and seed-audience cluster indexing.
- **First-Hour Engagement Rule:** Post the pinned CTA comment within 5 minutes of release and engage with initial replies within the first 60 minutes.

---

## 8. LIVE COMMENT-TO-DM WORKER & PROFILE CONVERSION GATES (LOCKED)
For EVERY new Instagram Reel, Carousel, or Campaign published on `@shyam.decode`:
1. **Register on Deployed Comment DM Dashboard Immediately Upon Publish:**
   - Dashboard URL: `https://ig-comment-dm.limitedmasterpiece.workers.dev/a/37381d68ca2a0869957289f9f787cfa4/app/automations`
   - Select account **`@shyam.decode`**, bind directly to the published Reel/Post (`Refresh posts`), and sync [`automations/resources.py`](file:///D:/AI%20Reel/automations/resources.py).
   - **Keyword Rules:** Add the Reel's main keyword plus natural synonyms (`GUIDE`, `LINK`, `PROMPT`, `SETUP`) — **every keyword MUST be `>= 3` characters** (`2-char` words like `YT`/`AD`/`AI` are rejected with HTTP `400` by the Worker API).
   - **Follow Gate Mandatory:** Switch **ON** `Require verified Instagram follow before sending resource` (`Looks like you're not following yet! Follow @shyam.decode...`), verify `Resource URL` and clean Final DM copy (never concatenate `{resourceUrl}` into existing greetings), add 2–3 varied public comment replies, and toggle **`Active Status` ON (`Live`)** before saving.
2. **Compressed 3-Line Follow-Gated Caption Rule:**
   - Keep Instagram captions to **3–4 mobile lines** visible *before* `... more`: outcome hook (`<= 125` chars), 1-line mechanism/contrast, **`Follow karke comment karo "<KEYWORD>"`** (zero competing `Link in bio` asks), and strict `<= 5` hashtags.
3. **3:4 Profile Grid Safe Cover Rule (Frame 0):**
   - Instagram center-crops `9:16` (`1080×1920`) Reel frames to **`3:4` (`1080×1440`, trimming top/bottom `240px`)** on the main grid. Center Frame-0 headlines strictly inside **`X: 90..990`, `Y: 300..1580`** and NEVER leave `UNVERIFIED` or debug labels on Frame 0.
4. **Unified Handle:** Use **`@shyam.decode`** everywhere across Instagram, YouTube Shorts, on-screen footers, and DM templates (never `@shyamdecoded` or unavailable `shyamdecode.com`).
