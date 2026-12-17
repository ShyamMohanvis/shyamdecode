# STUDIO VIRAL OS: Autonomous Short-Form Video & Growth Architecture
> Synthesized from:
> 1. `sergebulaev/instagram-skills` (Audience Insights, Humanizer, Retention Heuristics)
> 2. `social-media-skills/skills` (Viral Reverse Engineering, Short-Form Scripting, Storyboarding)
> 3. `coreyhaines31/marketingskills` (High-Converting Copywriting, Lead Magnets, CRO)
> 4. `yanhua1010/self-media-content-workflow` (Trend Radar, Content Briefs, Multi-Platform Distribution)
> 5. `SHYAM_WARM_RED_EDITORIAL_V2` (Visual Style, Viraj Voice Profile, Evidence Rigor)

---

## 1. The 5-Stage Studio Production Pipeline

```
┌────────────────────────────────────────────────────────────────────────┐
│ STAGE 1: TREND RADAR & FORENSIC DISCOVERY                              │
│ Tools: self-media-trend-radar, ig-audience-insights, niche-research    │
│ Input: GitHub Trending, Hugging Face, arXiv, X, Developer Discontent   │
│ Gate:  Topic must have concrete numbers (>100k stars, $0 cost, 10x)    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ STAGE 2: HIGH-STAKES HOOK & VALUE PROP ENGINEERING                     │
│ Tools: ig-hook-extractor, hook-generator (v3), copywriting, ig-human   │
│ Heuristics: Pattern interrupt, <12 words, zero filler, anti-slop       │
│ Gate:  hook_generator.py score >= 85.0 STRONG                          │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ STAGE 3: DUAL-TRACK BEAT SHEET & PHYSICAL AUDIO MASTERING               │
│ Tools: short-form-video-script, reels-scripting, reels_validator (v4)  │
│ Modes: V2 Editorial (45-55s, 115-145 words) OR Micro (28s, 70-78 words)│
│ Pacing: Visual pattern interrupt every <= 3.6s + infinite loop closure │
│ MANDATORY GATE: NO VOICE GENERATION WITHOUT EXPLICIT SCRIPT APPROVAL   │
│ Engine: ElevenLabs Viraj TTS (1.15x) + 140ms silence clamping + -15LUFS │
│ Gate:  reels_validator.py score >= 88.0 VIRAL ELITE                    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ STAGE 4: VISUAL STORYBOARDING & EDITORIAL MOTION SYSTEM                │
│ Tools: scripting-and-storyboarding, Remotion / Motion Canvas / FFmpeg  │
│ Aesthetic: SHYAM_WARM_RED_EDITORIAL_V2 (Cream #ECD794, Crimson #AE0805)│
│ Typography: Bold uppercase phrase cards (<= 5 words, 9:16 safe zone)   │
│ Gate:  Zero ghost text, zero watermark words, authentic proof footage  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ STAGE 5: CONVERSION ARCHITECTURE & DISTRIBUTION LAUNCH                 │
│ Tools: call-to-action, lead-magnets, social-selling-and-dm, post-score │
│ Deliverable: 1-word uppercase DM trigger, verified bio landing page    │
│ Gate:  post_scorer.py score >= 90.0 VIRAL ELITE                        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Heuristics & Rules from the 4 Integrated Skill Suites

### A. Retention & Humanization (`sergebulaev/instagram-skills`)
- **Hook Timing**: Spoken within the first 1.8 seconds. On-screen text card displayed at **Frame 1**.
- **Humanizer Guardrail**: Strip all written artifacts. Convert compound sentences into short, punchy colloquial speech that breathes naturally when read aloud.
- **Micro-Beats**: Never hold a single visual frame or unmoving UI card for longer than 3.6 seconds.
- **Infinite Loop Closure**: The final line of the spoken script must end on a key noun that seamlessly flows back into Beat 1.

### B. High-Momentum Video Mechanics (`social-media-skills/skills`)
- **Dual-Track Scripting**:
  - *Track A (Spoken Narration)*: Conversational Hinglish / English tailored to the Viraj voice profile. Lead second 0 with *Breaking Drop*, *Autopilot Sleep Factory*, *Desi Contrast*, *Creator Opportunity Hijack*, *Object Misdirection*, or *Hinglish Utility Callout*—never slow preambles.
  - *Track B (On-Screen Editorial Cards)*: Pure uppercase English phrases (≤ 5 words per card) placed in the vertical 9:16 safe zone (`y=230px..1440px`), AND keep **Frame 0 / Cover headlines strictly inside the `3:4` Profile Grid Crop Safe Box (`X: 90..990, Y: 300..1580`)** with ZERO `UNVERIFIED` badges.
- **Visual Pattern Interrupts**: Alternate between high-contrast editorial headline cards, live dark terminal commands, and authentic software workflows.

### C. Conversion Rate Optimization & Value Props (`coreyhaines31/marketingskills` + 10-Creator Study)
- **High-Converting Lead Magnet**: Never ask for comments without delivering real, high-value, downloadable assets (cheatsheet, 1-command installer, boilerplate repository, tested copy-paste prompts).
- **2–4 Line Caption Compression + Follow-Gated Trigger**: Keep Instagram Reel captions to **3–4 punchy lines** above the `... more` fold (outcome line `<=125` chars + **Follow-gated DM trigger** e.g. `Follow karke comment karo "APP"` — or `Follow karo aur kuch bhi comment kar do` on high-velocity hooks). Never split attention with a competing `"Link in bio"` CTA (`14.3x` penalty measured on `@vaibhavsisinty`). On YouTube Shorts, use a Related Video + pinned comment resource kit rather than pushing viewers off-platform.
- **Targeted Hashtag Cap (<= 5 Tags)**: Instagram caps posts/reels at **5 targeted niche hashtags**; exceeding 5 hurts classification. Never include unavailable custom domain URLs. Unified handle everywhere: **`@shyam.decode`**.

### D. Industrialized Production Workflow (`yanhua1010/self-media-content-workflow`)
- **Standardized Episode Package**: Every reel must include:
  1. `SCRIPT_BEATS.md` (Dual-track timed beat sheet with visual cues).
  2. `AUDIO_MASTER.wav` (Normalized broadcast master: 48kHz, mono, -15 LUFS, -1.0 dBTP).
  3. `ON_SCREEN_CARDS.txt` (Validated uppercase text cards).
  4. `CAPTIONS.txt` (3–4 line compressed Instagram caption above `... more` with Follow-Gated DM trigger + `<= 5` tags, plus YouTube Shorts metadata).
  5. `VALIDATION_REPORT.json` (Combined automated test scores across `hookscore.py`, `caption.py`, `reels_validator.py`, `post_scorer.py --mode v2`).
  6. **Live Comment-DM Registration**: Register an `Active (On)` Follow-Gated rule (`>= 3`-char keywords + verified `Resource URL` + Final DM kit) on [`https://ig-comment-dm.limitedmasterpiece.workers.dev/a/37381d68ca2a0869957289f9f787cfa4/app/automations`](https://ig-comment-dm.limitedmasterpiece.workers.dev/a/37381d68ca2a0869957289f9f787cfa4/app/automations) under **`@shyam.decode`** and mirror it in `automations/resources.py`.

---

## 3. Brand Aesthetic Integration: `SHYAM_WARM_RED_EDITORIAL_V2`

- **Palette**:
  - Background Plate: Textured warm cream `#ECD794`
  - Editorial Accents / Pill Badges: Crimson red `#AE0805`
  - Typography: Deep ink `#240806` / White on red
- **Forbidden Elements**:
  - Sci-fi glowing neon grids, cyan matrices, floating holographic phones.
  - Giant faded watermark text or ghost words in backgrounds.
  - Unverified claims or synthetic mockups presented as real software.

---

## 4. The Creator Intelligence Engines & Operational Rules

### A. The 6 Indian Tech Titans (~2M–5M+ Followers)
*Forensic adaptation for mass Hinglish viral retention, everyday pain points, and ManyChat comment automation.*

| Creator | Tactical Superpower | Applied Retention Technique in Shyam Decode |
| :--- | :--- | :--- |
| **Naman Deshmukh** (@namandeshmukh) | Warning Alerts & Loss Aversion | **The Loss Aversion Opener**: `⚠️ Ye galti mat karna... / Wi-Fi band karo...`. Zero academic jargon; everyday relatable pain points. |
| **Tech Iela** (@tech_iela) | Secret Tool & Edutainment | **Fast 1.5s B-Roll Cuts & Edutainment**: `Ye 1 secret website / tool aapka 2 ghanta bacha dega`. High-energy conversational momentum. |
| **Vaibhav Sisinty** (@vaibhavsisinty) | AI Career Leverage & ManyChat CTA | **The 90% Power & Keyword Automation**: `Stop using ChatGPT like this... You are wasting 90% power`. `Comment "AI"` for direct DM guide. |
| **Beebom** (@beebomco) | Crisp Cinematography & Live Testing | **Objective Live Testing & Macro Zooms**: `This new AI feature is actually insane`. Live screen testing, hype-busting, pristine audio. |
| **Technical Sagar** (@thetechnicalsagar) | Cybersecurity & Privacy Defense | **The Data Leak & Surveillance Alert**: `Aapka private code aur personal data cloud par leak ho raha hai!`. 100% offline self-defense. |
| **Ansh Mehra** (@anshmehra.in) | Aesthetic UI/UX & Creative Stack | **The 10-Lakh Agency Framework**: `Stop making amateur UI. Here is the 10-lakh agency stack`. Clean typography, visual elevation. |

### B. The 7 Global AI Creators
*Analytical deep dives, paper forensics, and global engineering paradigms.*

| Creator | Tactical Superpower | Applied Retention Technique in Shyam Decode |
| :--- | :--- | :--- |
| **Rowan Cheung** (@rowancheung) | Breaking News Speedrun (170 WPM) | **3s Face / 90% Demo Rule**: Avatar/presenter on screen $\le$ 3s; 90%+ rapid live UI capture, terminal runs, and product demos. |
| **Two Minute Papers** (Dr. Károly) | Visual Wonder & Mechanism | **Intuition-First Rule**: Intuitive visual analogy before code/math; "Look at this terminal", "What a time to be alive!". |
| **AI Explained** (@aiexplained) | Benchmark Forensics & Hype-Busting | **Primary-Source Red-Line Rule**: Contrast marketing claims with cold hard test cases (e.g. 200-line vibe coding collapse). |
| **Nate Herk** (@nateherk) | Agent Automation ROI | **Finished Result in First 10s + Live Error Debugging**: Show the completed workflow first; debug JSON/API errors live on camera to build trust. |
| **Matt Wolfe** (@mreflow) | Curation Filter Authority | **98% Slop vs 2% Gold Rule**: Filter out 50 shiny wrappers down to the 1 open-source tool that actually matters. |
| **Kevin Stratvert** (@KevinStratvert) | Frictionless 1-Command Setup | **Zero-Fluff Prerequisite Clearout**: Eliminate setup drop-off in first 10 seconds; highlight 1-command install (`npx / pip`). |
| **Allie K. Miller** (@alliekmiller) | High-Status Strategic Leverage | **3-P Framework & Strategic Moat**: Frame developer tools as unfair professional leverage; high-whitespace mobile scannability. |

---

## 5. Mandatory Studio Production Gates

1. **Script Approval Gate**:
   - When asked for a script, provide **ONLY** the script, hook options, dual-track beat sheet, on-screen text cards, and validation metrics.
   - **ABSOLUTELY NO VOICE GENERATION (ElevenLabs, TTS, etc.) WITHOUT EXPLICIT USER SCRIPT APPROVAL.**
2. **Visual Purity Gate**:
   - Full compliance with `SHYAM_WARM_RED_EDITORIAL_V2` (warm cream `#ECD794`, crimson `#AE0805`, ink `#240806`).
   - Zero ghost typography, zero watermark lettering, zero synthetic mockups.
3. **Spec & Portability Gate**:
   - All skills must strictly adhere to the agent skill specification. No tool contracts may be broken.


