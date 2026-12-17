# SHYAM DECODE — SCRIPT & HOOK QA SPECIFICATION
## Version 1.0 — Hook Optimization & Content Lock Governance

**Brand:** **Shyam Decode** (`@shyam.decode`)  
**Engine Implementation:** `src/distribution/hook_optimizer.py`  
**Governing Rulebook:** `REEL_GROWTH_RULEBOOK.md`

---

## 1. The Six Hook Archetypes (For New, Unlocked Scripts)

For every new episode entering pre-production, six distinct hook candidates must be authored and evaluated before voice recording:

| # | Archetype | Narrative Strategy | Example Spoken Opening (Hinglish) | On-Screen Headline (English) |
|---|---|---|---|---|
| 1 | **Visible Result First** | Show the running app or terminal output within 1.5s | *"Ye dekho: ek single prompt se poora software tayar hai."* | `APP GENERATED|IN 60 SECONDS` |
| 2 | **Unexpected Comparison** | Contrast two familiar tools in a counter-intuitive way | *"ChatGPT se code likhwana theek hai, par 5 AI agents ka team kaisa rahega?"* | `CHATGPT VS|AGENT TEAMS` |
| 3 | **Common Expensive Mistake** | Expose a costly architectural mistake or token drain | *"Cloud API bills pe hazaron kharch karne se pehle, ye 3 tools dekh lo."* | `STOP WASTING|API CREDITS` |
| 4 | **Time-Saving Demo** | Show automating a tedious 2-hour task in seconds | *"2 ghante ka boilerplate code ab 10 second me convert hoga."* | `CONVERT CODE|INSTANTLY` |
| 5 | **Surprising Technical Fact** | Reveal an under-the-hood engineering reality | *"671 billion parameters, par active sirf 37 billion. Kaise?"* | `HOW DEEPSEEK|ACTUALLY WORKS` |
| 6 | **Practical Developer Shortcut** | Offer an immediately actionable repo or VS Code trick | *"VS Code me ye ek extension add karo, code explain aur translate dono honge."* | `ESSENTIAL VS CODE|AI TOOL` |

---

## 2. Hook Evaluation Rubric

Each candidate hook is rated on a 3-point scale (`HIGH` = 3, `MEDIUM` = 2, `LOW` = 1) across 7 criteria:

1. **First 2s Clarity:** Does the viewer understand the subject matter within 2 seconds?
2. **Specificity:** Does it name concrete tools or numbers rather than vague "AI magic"?
3. **Credibility:** Is the statement verifiable, avoid clickbait falsehoods, and preserve trust?
4. **Curiosity Gap:** Does it provoke a genuine question that only watching will resolve?
5. **Visual Demonstrability:** Can our 2D code-generated motion engine illustrate it immediately?
6. **Natural Hinglish Delivery:** Does it roll off the tongue naturally in Viraj's voice without awkward translation stumbles?
7. **Content Alignment:** Does the body of the Reel completely fulfill this exact hook promise?

> [!CAUTION]
> **Strict Editorial Prohibition:** A hook must **never** promise something that the Reel's technical scenes cannot demonstrate. High-dropoff clickbait destroys channel trust and algorithmic recommendation.

---

## 3. Content Lock Governance (For Approved / Historical Scripts)

When a script has been approved by the user (as in Episode 001, Episode 002/004, and Episode 003), its spoken narration is **permanently locked**.

### What CANNOT Be Changed:
* ❌ Spoken Hindi/Hinglish script words.
* ❌ ElevenLabs Viraj audio recording and timing.
* ❌ Factual claims and tool names.

### How Locked Scripts Are Optimized:
1. **First-Frame Visuals:** Upgrade the opening frame artwork to feature high-contrast, topic-specific objects (e.g., three glowing terminal nodes with distinct accent colors).
2. **On-Screen Editorial Headlines:** Use clear English headline typography (`Nirmala UI`, 76pt) inside the top safe zone (`Y = 245px`) to deliver immediate clarity even when muted.
3. **Pacing & Cut Alignment:** Align visual cuts precisely to speech boundaries, removing dead gaps >500ms without clipping consonant tails or breathing.
4. **Caption Staging:** Apply highlight color (`#FFCE73`) to tool names (`ChatDev`, `CodeGeeX`, `DeepSeek V3`) in the two-line contrast plate.
5. **Cover Art & Titles:** Craft two high-impact cover options and 5 search-optimized YouTube titles to drive click-through.

---

## 4. Episode 002 Application & Verification

* **Episode:** `ep004-open-ai-tools` ("3 AI Tools Every Developer Should Know")
* **Script Lock Status:** **LOCKED** (Approved narration hash: `275f7f9f197327584d408a143182ca1bc6a7e6f28f3e2ccefb8c57e2b13766ea`).
* **Spoken Narration:** Retained 100% untouched.
* **On-Screen Presentation Upgrades:**
  * Headline 1: `3 AI TOOLS|FOR DEVELOPERS`
  * Headline 2: `PICK THE|RIGHT AI TOOL`
  * Scene Cuts: 12 structured scenes moving through ChatDev (multi-agent workflow), CodeGeeX (VS Code extension), and DeepSeek V3 (671B model weights).
  * Outro: Centered reveal of **`@shyam.decode`** holding through frames 1307–1379.
