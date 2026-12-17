---
name: shyam-reels-scripting
description: "Drafts and evaluates high-retention technical and creator-workflow short-form scripts for @shyam.decode using Modern Story Arc, Dopamine Addiction Loop, 6-Hook Lab, conversational Hinglish voice rules, diagram-over-bullets beats, fact-checking ledgers, and CTA verifiability."
---

# Shyam Reels Scripting: High-Retention Storytelling (`@shyam.decode`)

This skill guides script creation and review for Instagram Reels and YouTube Shorts on **`@shyam.decode`** (using `brand-profile.md`, `brand/shyam_decode_editorial_v2/04_FUTURE_REEL_PLAYBOOK.md`, and `.agents/skills/kallaway-viral-playbook/SKILL.md`).

---

## 1. Voice, Language & Subtitle Separation

1. **Dual-Track Script Authoring:**
   - **Spoken TTS Track (Viraj `1.08×–1.15×`):** Natural conversational Indian Hinglish for ElevenLabs synthesis; short active clauses (`"Log ₹50k studio par kharch karte hain — lekin sirf ek photo se..."`).
   - **Editorial On-Screen Headlines:** Crisp uppercase English (`1–2` short lines; mixed tension between dark/cream lead line and crimson/gold contrast phrase; max `5–12` words on any visual diagram).
   - **Subtitles Banner (`cy = 1580`):** Punchy **Latin Hinglish** (`Segoe UI Bold`, `32–36pt`, `3–6` words per chunk with `#EBAF1E` keyword stress highlights). **Never output raw Devanagari directly into automated Pillow/FFmpeg renderers** to avoid decomposed matras (`कयिा`).
2. **Zero Filler Intros & Anti-AI Slop Directives:**
   - **Banned Openers:** `आज हम बात करेंगे...`, `नमस्ते दोस्तों...`, `Hey guys`, `In this video`, `Here's what nobody tells you`. Start mid-tension (`70/100`) at frame 0.
   - **Banned Clichés:** Binary `"It's not X. It's Y."`, `"The future isn't coming"`, `delve`, `leverage`, `robust`, `cutting-edge`, `game changer`, `unlock the power`.
3. **Pacing & Duration Lock:**
   - Default Episode Window: **45.0–55.0 seconds** (sweet spot `47–52s`, ~115–145 spoken words at `1.08×–1.15×`; tight 30–40s cuts allowed for pure quick-tip Shorts).
   - **Diagram Density:** Visual graphics carry `<= 12` words total — never write 5-line bulleted PowerPoint slides into the visual column.

---

## 2. The 6-Hook Lab + Kallaway 3-Part Viral Gate

For every script candidate, draft **6 distinct opening hooks** across archetypes AND ensure the selected winner passes the **3-Part Viral Gate (`0.0s – 3.5s`)**:
1. **Context Lean:** Concrete tool/subject + stakes for an Indian creator, dev, freelancer, or small business.
2. **Headfake Contrast (`Lekin` / `Par` / `But`):** Invert what viewers assume (`90% log X karte hain... lekin...`).
3. **Visual Stun Gun Alignment:** Spoken line == Headline == Frame-0 hero visual inside IG `3:4` safe crop (`X: 90..990, Y: 300..1580`).

| Hook Archetype | Formula | Example Hook |
|---|---|---|
| **1. Number-Led Transformation** | `[Metric Cost/Time] -> [AI Result]` | "Sirf 1 photo se ₹50,000 wala moving product ad — bina shoot ke!" |
| **2. Kallaway Headfake Contrast** | `[Safe Belief] + Lekin + [Opposite Mechanism]` | "Log ChatGPT mein prompts copy-paste kar rahe hain, lekin ek Claude skill poora game badal deti hai." |
| **3. Diagnostic / Retention Trap** | `99% log [Tool] mein ye galti karte hain` | "AI Reels par itni mehnat ke baad bhi 200 views kyun ruk jaate hain? Ye graph dekho." |
| **4. Practical Time-Savings** | `[Slow Pain] -> [Single Workflow]` | "6 ghante ki Reel editing band karo — ye workflow 80% kaam automate karta hai." |
| **5. Warning / Cost Mistake** | `[Common Habit] -> [Failure Mode]` | "Normal prompts se product photo animate karoge toh label distort ho jayega." |
| **6. Paradigm / Story Arc Shift** | `[Old Model Dead] -> [New System]` | "Purane AI image tools bhool jao — ab agent skills poori animated kahani banati hain." |

Score candidates via `python .agents/skills/ig-reel/hookscore.py` (`/100` heuristic) + 25-pt specificity/curiosity/credibility/naturalness/visual rubric.

---

## 3. Modern Story Arc & 4-Step Dopamine Loop (`45–55s`)

Never write flat linear tutorials. Engineer oscillating mini-peaks (`Peak → Release → Peak`) every **8–12 seconds**:

```
0s      4s              11s            17s             28s            38s        46s      52s
|-PEAK1-|-- BIG Q LOOP --|-PEAK2 HEADFAKE-|-HAWK-EYE DEMO-|-PEAK3 WARNING-|-PEAK4 SCALE-|-DM CTA-|
 70->90%   Before/After     Cost/Gap         UI / Diagram    Understanding   Bonus/Curve   KEYWORD
```

1. **Beat 1 — Hook (`0–4s`, `70 → 90/100`):** Final cinematic output + Stakes + Headfake teaser.
2. **Beat 2 — Big Question (`4–11s`):** Before/After contrast opening an irresistible curiosity gap.
3. **Beat 3 — Headfake Pivot (`11–17s`, `#AE0805` Red Plate):** Cost shock (`₹30k–₹50k` vs `₹0`) or `DivergingHeadfakePaths` diagram.
4. **Beat 4 — Hawk-Eye Concrete Proof (`17–28s`):** Real UI demo (`PromptInputMockupCard` / `9:16` recording) on ONE specific artifact — **no command/setup spoiler** in public script if deliverable is a DM magnet.
5. **Beat 5 — Warning Trap (`28–38s`):** Why standard approaches fail (`ComprehensionMeterCard` / `BucketHubDiagram`, max `5–12` words).
6. **Beat 6 — Scale / Deliverables (`38–46s`):** Multiple styles or what's packed in the free kit (`RetentionComparisonCurve`).
7. **Beat 7 — Single-Keyword DM CTA (`46–52s`):** `Follow karke comment karo "<KEYWORD>"` (`>= 3` chars, pre-verified live deliverable, zero competing `Link in bio`).

---

## 4. Fact-Checking Ledger & Script Approval Gate

Bind every claim to verifiable evidence (`DOCUMENTED FEATURE`, `LOCAL BENCHMARK`, `ILLUSTRATIVE SIMULATION`). **UNVERIFIED = BANNED.**
Score `/100` (`Factual >= 27/30`, `Naturalness >= 21/25`, `Modern Arc Hooks >= 17/20`, `Duration 45–55s >= 12/15`, `DM Resource >= 9/10`).
**Script Approval Gate:** Output hook options, beat sheet, diagram plan, and caption first — **NO TTS audio synthesis before user confirmation** when script approval is required.
