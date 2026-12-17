# SHYAM DECODE — TOPIC RESEARCH WORKFLOW & OPPORTUNITY ENGINE

**Official Brand:** **Shyam Decode** (`@shyam.decode`)  
**Pipeline Integration:** `src/distribution/research_engine.py`  
**Data Standards:** Strictly discrete source attribution; zero fabricated metrics.

---

## 1. The Three-Stream Research Framework

Every candidate episode for Shyam Decode must be substantiated by three independent, verifiable research streams before entering production.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        THREE-STREAM RESEARCH ENGINE                     │
│                                                                        │
│   ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────┐ │
│   │  Stream A: Search  │  │  Stream B: Social  │  │ Stream C: Facts  │ │
│   │    Intelligence    │  │  Content Reference │  │   Verification   │ │
│   │  (OpenSEO Adapter) │  │(Instagram/YouTube) │  │ (Official Ledger)│ │
│   └─────────┬──────────┘  └─────────┬──────────┘  └─────────┬────────┘ │
│             │                       │                       │          │
│             └───────────────────────┼───────────────────────┘          │
│                                     ▼                                  │
│                    ┌─────────────────────────────────┐                 │
│                    │    Topic Opportunity Engine     │                 │
│                    │    (9 Qualitative Criteria)     │                 │
│                    └────────────────┬────────────────┘                 │
│                                     ▼                                  │
│                    ┌─────────────────────────────────┐                 │
│                    │     Top 3 Ranked Candidates     │                 │
│                    │   & Recommended Production Green │                 │
│                    └─────────────────────────────────┘                 │
└────────────────────────────────────────────────────────────────────────┘
```

### Stream A: Search Intelligence (OpenSEO Adapter)
* **Objective:** Map developer curiosity, search intent, and query variations.
* **Component:** `src/distribution/openseo_adapter.py`
* **Data Fields Captured:**
  * Core topic seeds and expanded related queries.
  * Search intent classification (`informational`, `navigational`, `commercial`, `technical_setup`).
  * Geographic market (India `IN` priority) and language.
  * **Strict Data Integrity Rule:** Google web search volume is marked *Unavailable* when paid DataForSEO calls are gated ($0.00 ceiling). Search volume is **never** fabricated and **never** conflated with Instagram Reels or YouTube Shorts reach.

### Stream B: Social Content Research (Reference Intelligence)
* **Objective:** Study visual pacing, hook concepts, and presentation patterns across publicly verifiable social tech videos.
* **Component:** `SocialReferenceEntry` in `src/distribution/research_engine.py`
* **Data Fields Captured:**
  * Reference URL and publication timestamp.
  * First-frame visual concept and opening spoken hook.
  * Runtime and visual storytelling technique (2D schematic, screencast, motion graphics).
  * Demonstrated developer benefit and CTA structure.
  * Available public engagement figures (views, likes) marked unmeasured if private.
  * Verification tag confirming whether video and audio were directly inspected.
* **Strict Anti-Plagiarism Rule:** Competitor scripts, voice recordings, and artwork must **never** be copied. We study structural pacing and format patterns to create original, superior, code-generated assets.

### Stream C: Official Technical Fact Verification
* **Objective:** Establish an immutable ledger of verified facts, version compatibility, and real-world costs.
* **Component:** `TechnicalFactVerification` in `src/distribution/research_engine.py`
* **Data Fields Captured:**
  * Exact tool version and primary source repository URL.
  * Feature verification (confirmed via docs/repo tests).
  * Open-source license (e.g., Apache-2.0, MIT) vs. proprietary weights.
  * Access reality & hardware requirements (VRAM, cluster needs, local vs. cloud).
  * Hosted API pricing rate cards and token fee caveats.
  * Verification date and auditor signature.

---

## 2. Topic Opportunity Evaluation Criteria

Candidate topics are evaluated across 9 weighted qualitative dimensions:

| # | Criterion | Weight | Evaluation Focus |
|---|---|:---:|---|
| 1 | **Audience Relevance** | 1.2 | Does this directly impact developers, engineers, and AI builders in India? |
| 2 | **Search Intent** | 1.0 | Are developers actively searching for setup guides, vs comparisons, or pricing? |
| 3 | **Timeliness** | 1.1 | Is this technology actively evolving, recently updated, or newly trending? |
| 4 | **Practical Usefulness** | 1.2 | Can the viewer take immediate action or avoid a costly mistake after watching? |
| 5 | **Visual Demonstrability** | 1.3 | Can this be illustrated through original 2D motion graphics and code pipelines? |
| 6 | **Shareability** | 1.2 | Does the Reel contain an undeniable insight that developers will forward to peers? |
| 7 | **Evidence Strength** | 1.1 | Are there open-source repos, benchmarks, and official documentation available? |
| 8 | **Production Feasibility** | 1.0 | Can this be rendered within the 48-second budget using the existing Python engine? |
| 9 | **Follow-up Resource** | 1.0 | Can we supply a high-value, mobile-readable checklist or guide as a CTA payoff? |

---

## 3. Future Candidate Pipeline Evaluation

Using the Topic Opportunity Engine (`src/distribution/research_engine.py`), five upcoming episode concepts were analyzed:

### Candidate Pool
1. **Topic 1: "Local LLM Inference with Ollama & DeepSeek R1"**
   * *Summary:* How to run high-reasoning open-weights models completely offline on developer laptops without cloud API billing.
   * *Ratings:* Audience: HIGH | Intent: HIGH | Timeliness: HIGH | Utility: HIGH | Visual: HIGH | Shareability: HIGH | Evidence: HIGH | Feasibility: HIGH | Resource: HIGH.
   * *Weighted Score:* **31.3 / 31.5**
2. **Topic 2: "Cursor vs Windsurf vs GitHub Copilot: The IDE War"**
   * *Summary:* Side-by-side architectural comparison of context retrieval and agent editing inside modern AI code editors.
   * *Ratings:* Audience: HIGH | Intent: HIGH | Timeliness: HIGH | Utility: HIGH | Visual: HIGH | Shareability: HIGH | Evidence: HIGH | Feasibility: MEDIUM | Resource: HIGH.
   * *Weighted Score:* **30.3 / 31.5**
3. **Topic 3: "Building an Autonomous Agent Team with CrewAI"**
   * *Summary:* Visual breakdown of agent memory, sequential vs hierarchical processes, and avoiding runaway token loops.
   * *Ratings:* Audience: HIGH | Intent: MEDIUM | Timeliness: HIGH | Utility: HIGH | Visual: HIGH | Shareability: HIGH | Evidence: HIGH | Feasibility: HIGH | Resource: HIGH.
   * *Weighted Score:* **29.3 / 31.5**
4. **Topic 4: "vLLM vs Ollama: Production Serving Architecture"**
   * *Summary:* Continuous batching and PagedAttention explained visually for backend engineers.
   * *Ratings:* Audience: MEDIUM | Intent: MEDIUM | Timeliness: MEDIUM | Utility: HIGH | Visual: HIGH | Shareability: MEDIUM | Evidence: HIGH | Feasibility: HIGH | Resource: MEDIUM.
   * *Weighted Score:* **24.5 / 31.5**
5. **Topic 5: "Vector Database Indexing: HNSW vs IVFFlat"**
   * *Summary:* Low-level vector similarity search trade-offs in PostgreSQL and specialized vector stores.
   * *Ratings:* Audience: LOW | Intent: MEDIUM | Timeliness: LOW | Utility: MEDIUM | Visual: HIGH | Shareability: LOW | Evidence: HIGH | Feasibility: HIGH | Resource: MEDIUM.
   * *Weighted Score:* **19.8 / 31.5**

---

## 4. Top 3 Ranked Topics & Production Recommendation

```
[Rank 1] Local LLM Inference with Ollama & DeepSeek R1 ──► SCORE: 31.3 (RECOMMENDED)
[Rank 2] Cursor vs Windsurf vs GitHub Copilot           ──► SCORE: 30.3
[Rank 3] Building an Autonomous Agent Team with CrewAI ──► SCORE: 29.3
```

### Recommendation Decision
* **Selected Production Green-Light:** **Topic 1 — Local LLM Inference with Ollama & DeepSeek R1**
* **Editorial Rationale:**
  * Highest developer urgency: Addresses the severe pain of high cloud API bills and enterprise privacy restrictions.
  * Visual storytelling match: The Python renderer can effortlessly illustrate the memory footprint comparison, quantization steps (FP16 vs Q4_K_M), and token generation throughput.
  * Follow-up payoff: Unlocks the companion guide `LOCAL_LLM_SETUP_CHEATSHEET.pdf` with verified hardware requirements and terminal setup commands.
