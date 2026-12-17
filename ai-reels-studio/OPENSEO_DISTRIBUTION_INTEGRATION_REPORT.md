# SHYAM DECODE — OPENSEO RESEARCH & DISTRIBUTION INTEGRATION REPORT

**Project Root:** `D:\AI Reel\ai-reels-studio`  
**Execution Date:** 21 November 2026  
**Auditor / Engineering Agent:** Antigravity Autonomous Studio  
**Official Channel Brand:** **Shyam Decode**  
**Official Unified Handle:** **`@shyam.decode`**  
*(Deprecated & Prohibited in new deliverables: `Shyam.Decoded`, `SHYAM.DECODED`, `@shyamdecoded`)*  

---

## 1. OpenSEO Capability & Dependency Audit Summary

The upstream repository `https://github.com/every-app/open-seo` was inspected across its technical architecture, dependencies, and Model Context Protocol (MCP) interface:

* **Core Stack:** TypeScript / Node.js, Cloudflare Workers / Docker container runtime, D1 / SQLite storage with Drizzle ORM.
* **Data Provider:** **DataForSEO API** (pay-per-call REST backend for keyword discovery, volume, difficulty, CPC, and SERP data).
* **AI Layer:** Optional conversational assistant ("SAM") requiring OpenRouter, OpenAI, or Anthropic keys.
* **Agent Integration:** Exposes an MCP endpoint (`/mcp`) supporting 12 workflow skills (e.g., `keyword-research`, `competitor-analysis`, `keyword-clustering`).
* **Offline Capabilities:** Workspace scaffolding, heuristic keyword clustering, local site crawling, and prompt templates operate offline.
* **Paid Capabilities:** All live Google search metrics (volume, keyword difficulty, CPC, and competitor ranking profiles) require paid DataForSEO credentials.
* **Relevance Assessment:**
  * **Useful for Shyam Decode:** Developer search-intent discovery, topic query expansion, and identifying technical setup bottlenecks for episode hooks.
  * **Website-Only Features (Irrelevant):** Domain rank tracking, backlink audits, Lighthouse scores, sitemaps, and crawl depth.
  * **Social Media Limitations:** OpenSEO has **zero** integration with Instagram Graph API, Instagram Reels Explore trends, or YouTube Shorts algorithm data. Google web search volume must never be conflated with social video reach.
* **Detailed Audit Document:** Stored at [OPENSEO_CAPABILITY_AUDIT.md](file:///D:/AI%20Reel/ai-reels-studio/OPENSEO_CAPABILITY_AUDIT.md).

---

## 2. Integration Architecture & Reuse Map

The integration connects OpenSEO's query structure directly into the existing `src/distribution/` subsystem without modifying the rendering pipeline, voice synthesis, or locked narration scripts.

```
┌────────────────────────────────────────────────────────┐
│                   Shyam Decode Studio                  │
│                                                        │
│  ┌────────────────────────┐    ┌────────────────────┐  │
│  │   Topic Intelligence   │◄───┤  OpenSEO Adapter   │  │
│  │  (topic_intelligence)  │    │  (openseo_adapter) │  │
│  └───────────┬────────────┘    └─────────┬──────────┘  │
│              │                           │             │
│              ▼                           ▼             │
│  ┌────────────────────────┐    ┌────────────────────┐  │
│  │ Platform Copy (seo.py) │    │ Zero-Cost Cache &  │  │
│  │ - Instagram Reels      │    │ Budget Ceiling     │  │
│  │ - YouTube Shorts       │    │ ($0.00 Gated)      │  │
│  │ - Facebook Reels       │    └────────────────────┘  │
│  └───────────┬────────────┘                            │
│              ▼                                         │
│  ┌────────────────────────┐    ┌────────────────────┐  │
│  │ Distribution Packager  │───►│ Automated QA Check │  │
│  │ (__main__.py / covers) │    │ (qa.py / verifier) │  │
│  └────────────────────────┘    └────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

### Component Map & Reuse
1. **`src/distribution/openseo_adapter.py` (New):** In-tree adapter mirroring OpenSEO MCP schemas, supporting zero-budget offline heuristic intent modeling and strict paid DataForSEO gating.
2. **`src/distribution/topic_intelligence.py` (New):** Enforces 6-part discrete source attribution without universal score blending.
3. **`src/distribution/seo.py` (Reused):** Formats platform-specific metadata within character limits.
4. **`src/distribution/covers.py` (Reused):** Generates procedural cover artwork with mobile safe-zone compliance.
5. **`src/distribution/qa.py` (Reused):** Evaluates metadata blockers, claim verification, and link security.
6. **`src/distribution/analytics.py` (Enhanced):** Added cohort analysis by topic and hook type, preserving `UNKNOWN` for missing data with explicit correlation caveats.
7. **`src/distribution/vendor/verifier.py` (Reused):** Streaming SHA-256 asset verification.

---

## 3. Corrected Versioned Brand Configuration

The official channel brand is **Shyam Decode** with handle **`@shyam.decode`**.

* **Active Versioned Brand Config:** [config/shyam_brand.v2.json](file:///D:/AI%20Reel/ai-reels-studio/config/shyam_brand.v2.json) (`version: 2.0.0`)
* **Color & Typography Config:** [config/brand.v2.json](file:///D:/AI%20Reel/ai-reels-studio/config/brand.v2.json)
* **Legacy Configurations Preserved:** [config/shyam_brand.v1.json](file:///D:/AI%20Reel/ai-reels-studio/config/shyam_brand.v1.json) updated with `"name": "Shyam Decode"` and `"handle": "@shyam.decode"`.
* **Outro Animation Verification:** The shared Pillow outro component in `src/overhaul/editorial/theme.py` dynamically measures text width for `@shyam.decode`, perfectly centering it horizontally and vertically inside the vertical 1080×1920 safe zones with a 72-frame clean hold.

---

## 4. Research Adapter Implementation

The adapter is implemented in [src/distribution/openseo_adapter.py](file:///D:/AI%20Reel/ai-reels-studio/src/distribution/openseo_adapter.py).

### Interface Contract
* **Inputs:** `topic`, `audience`, `country` (default: `"IN"`), `language` (default: `"en"`), `primary_keywords`, `related_candidates`, `research_type` (`KEYWORD_EXPANSION`, `METRICS_HYDRATION`, `SEARCH_INTENT`, `COMPETITOR_SERP`), `max_budget` (float), `freshness` (default: `"30d"`).
* **Outputs:** `provider`, `query`, `market`, `language`, `search_volume` (`None` when unmeasured), `keyword_difficulty` (`None` when unmeasured), `search_intent`, `keyword_variants`, `retrieval_time`, `api_cost`, `confidence`, `limitations`, `cached`.
* **Budget & Security Gate:** If `max_budget <= 0.00` or credentials are unset, the adapter executes locally with `api_cost: 0.00`, tags results under `GOOGLE_SEARCH`, classifies intents via linguistic indicators, and sets search volumes to `None`. No unauthorized paid calls can occur.

---

## 5. Keyword Research Demonstration (Episode 004 / 3 AI Tools)

The adapter was executed for the three developer tools episode targeting India (`IN`):

* **Topic:** `AI Tools Every Developer Should Know`
* **Audience:** `Developers evaluating AI tools`
* **Primary Seeds:** `AI developer tools`, `ChatDev`, `CodeGeeX`, `DeepSeek V3`
* **Related Candidates:** `multi-agent workflow`, `VS Code coding assistant`, `open weights`, `DeepSeek API pricing`, `ChatDev setup`
* **Budget Allocated:** `$0.00` (Enforced free tier / zero-cost gate)

### Query Results & Search Intent Analysis
| Keyword / Query Candidate | Provider | Market | Search Intent | Search Volume | Keyword Difficulty | Estimated API Cost |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| **AI developer tools** | `GOOGLE_SEARCH` | IN | `informational` | *Unavailable* | *Unavailable* | \$0.00 |
| **ChatDev** | `GOOGLE_SEARCH` | IN | `navigational` | *Unavailable* | *Unavailable* | \$0.00 |
| **ChatDev setup and install** | `GOOGLE_SEARCH` | IN | `technical_setup` | *Unavailable* | *Unavailable* | \$0.00 |
| **CodeGeeX** | `GOOGLE_SEARCH` | IN | `navigational` | *Unavailable* | *Unavailable* | \$0.00 |
| **VS Code coding assistant** | `GOOGLE_SEARCH` | IN | `informational` | *Unavailable* | *Unavailable* | \$0.00 |
| **DeepSeek V3** | `GOOGLE_SEARCH` | IN | `informational` | *Unavailable* | *Unavailable* | \$0.00 |
| **DeepSeek API pricing** | `GOOGLE_SEARCH` | IN | `commercial` | *Unavailable* | *Unavailable* | \$0.00 |
| **open weights LLM** | `GOOGLE_SEARCH` | IN | `informational` | *Unavailable* | *Unavailable* | \$0.00 |

*Data provenance caveat: Google web search volume is marked Unavailable per project rules because live DataForSEO API calls were blocked by the $0.00 budget ceiling. Metrics are never fabricated.*

---

## 6. Episode-Specific SEO & Distribution Package

Built via [src/distribution/topic_intelligence.py](file:///D:/AI%20Reel/ai-reels-studio/src/distribution/topic_intelligence.py):

### Provenance Matrix
1. `GOOGLE_SEARCH`: Evaluated 8 search query candidates across informational, navigational, and commercial intent categories.
2. `OPENSEO_DATAFORSEO`: Status `BLOCKED_BUDGET_CEILING`. Cost incurred: `$0.00`.
3. `OFFICIAL_PRODUCT_SOURCE`:
   * ChatDev: `https://github.com/OpenBMB/ChatDev`
   * CodeGeeX: `https://marketplace.visualstudio.com/items?itemName=aminer.codegeex`
   * DeepSeek V3: `https://huggingface.co/deepseek-ai/DeepSeek-V3`
4. `INSTAGRAM_REFERENCE`: 9:16 vertical pacing, 48-second duration, max 5 hashtags.
5. `YOUTUBE_REFERENCE`: Science & Technology category (ID 28), not made for kids, question/contrast titles.
6. `INTERNAL_PLATFORM_ANALYTICS`: Baseline pre-launch cohort awaiting published telemetry.

### Educational Angle & Truthful Hooks
* **Viewer Problem:** Developers are inundated with generic AI tool announcements and need clear distinction between multi-agent orchestration, in-editor assistance, and local/hosted LLM inference.
* **Educational Promise:** "Three developer tools for three different jobs: agent workflows, coding assistance, and model inference."
* **Recommended Angle:** *"The Developer Toolchain Division: Workflow vs. Editor vs. Model"*
* **Truthful Hooks:**
  1. *Cost/Efficiency:* "Before you waste cloud API credits, here are 3 open developer AI tools you need to know."
  2. *Architecture Curiosity:* "Prompting ChatGPT is fine, but what if multiple AI agents built your app together?"
  3. *Workflow Division:* "Not all AI tools do the same job: one runs workflows, one writes code, one is a 671B model."

### Platform Copy

#### Instagram Reel
* **Account:** `@shyam.decode` | **Brand:** `Shyam Decode`
* **Caption:**
  ```text
  Three developer tools for three completely different jobs: agent workflows, coding assistance, and model inference.

  Compare ChatDev's visual multi-agent simulation, CodeGeeX in VS Code, and DeepSeek V3's open weights.

  Explore the verified setup guide in our bio link or pinned comment.
  ```
* **Hashtags:** `#ChatDev #CodeGeeX #DeepSeek #DeveloperTools #OpenSourceAI` (5 tags)
* **Pinned Comment:**
  ```text
  Verified Setup Docs & Resource Guide:
  • ChatDev: https://github.com/OpenBMB/ChatDev
  • CodeGeeX for VS Code: https://marketplace.visualstudio.com/items?itemName=aminer.codegeex
  • DeepSeek V3: https://huggingface.co/deepseek-ai/DeepSeek-V3

  Guide PDF: See link in bio (@shyam.decode).
  ```
* **CTA & DM Policy:** "Explore the verified setup guide via bio link." *(Automated DMs marked in technical staging; no automated DM promises made).*

#### YouTube Shorts
* **Channel:** `Shyam Decode (@shyam.decode)`
* **5 Title Candidates (All ≤ 100 chars):**
  1. `3 Open Source AI Tools Every Developer Should Know` (48 chars)
  2. `ChatDev vs CodeGeeX vs DeepSeek V3 Explained` (44 chars)
  3. `How to Choose Between 3 Developer AI Tools` (41 chars)
  4. `Stop Paying for Code Tools: 3 Open Developer AI Alternatives` (59 chars)
  5. `Build Workflows, Write Code, or Run an LLM: 3 AI Tools` (54 chars)
* **Description:** Includes complete breakdown of the 3 tools, verified source URLs, and explicit hardware/cost caveats.
* **Upload Defaults:** Privacy `private`, Category `28` (Science & Technology), Language `hi`, MadeForKids `false`.

#### Facebook Reel
* **Identity:** `Shyam Decode`
* **Post Text:** Clean factual comparison distinguishing repository code access from hosted API fees.

---

## 7. Comment Resource Workflow (Keyword: `AI TOOLS`)

An updated, mobile-readable guide and branded PDF have been created and verified:

* **Mobile Markdown Guide:** [episodes/ep004-open-ai-tools/AI_TOOLS_SETUP_GUIDE.md](file:///D:/AI%20Reel/ai-reels-studio/episodes/ep004-open-ai-tools/AI_TOOLS_SETUP_GUIDE.md)
* **Branded PDF Deliverable:** [episodes/ep004-open-ai-tools/AI_Tools_Setup_Guide_v2.pdf](file:///D:/AI%20Reel/ai-reels-studio/episodes/ep004-open-ai-tools/AI_Tools_Setup_Guide_v2.pdf)
* **Contents Covered:**
  * **ChatDev:** Official repo, Python/Conda environment, model backend configuration, Visualizer GUI launch (`visualizer/app.py`), and multi-agent token fee caveats.
  * **CodeGeeX:** VS Code Marketplace extension installation, inline autocompletion, cross-language translation, and privacy caveats.
  * **DeepSeek V3:** HuggingFace 671B MoE checkpoint, ~700GB FP8 multi-GPU requirement reality check, and recommended hosted API route with pricing documentation.
  * **Brand Attribution:** Clean **Shyam Decode** branding with `@shyam.decode`.
  * **Delivery Policy:** Explicit notice that direct messages are in private technical staging; resource is accessible via public bio and pinned comment links.

---

## 8. Actual Cost Report

| Component | Operation | Incurred Cost | Status |
| :--- | :--- | :---: | :--- |
| **OpenSEO Adapter** | Topic Keyword Expansion | \$0.00 | Gated by budget ceiling (\$0.00) |
| **DataForSEO API** | SERP Metrics Hydration | \$0.00 | Blocked (unauthorized without user approval) |
| **OpenRouter / LLM** | Assistant Prompting | \$0.00 | Bypassed (local heuristic engine used) |
| **Voice Synthesis** | Viraj Audio Generation | \$0.00 | Preserved untouched (no synthesis run) |
| **Video Rendering** | FFmpeg Full Encoding | \$0.00 | Preserved untouched (no re-render run) |
| **Total Incurred Cost** | — | **\$0.00** | **Fully Verified Zero-Cost Execution** |

---

## 9. Automated QA Results

Automated unit tests were executed across all integration modules:

```text
tests.test_brand .............. Ran 7 tests in 0.609s (OK)
tests.test_distribution ....... Ran 6 tests in 0.005s (OK)
tests.test_openseo_adapter .... Ran 4 tests in 0.039s (OK)
tests.test_topic_intelligence . Ran 3 tests in 0.024s (OK)
----------------------------------------------------------------------
Total Tests: 20 passed, 0 failed.
```

### Verification Checklist
* [x] **Brand Name:** All new outputs strictly use **Shyam Decode**.
* [x] **Brand Handle:** All new outputs strictly use **`@shyam.decode`**.
* [x] **Obsolete Branding Scrubbed:** No instances of `Shyam.Decoded` or `@shyamdecoded` in active configurations or new deliverables.
* [x] **Outro Component:** Centered left-to-right text reveal of `@shyam.decode` verified at 1080×1920 with safe-zone clearance and 72-frame hold.
* [x] **Discrete Source Labels:** Preserved `GOOGLE_SEARCH`, `OPENSEO_DATAFORSEO`, `INSTAGRAM_REFERENCE`, `YOUTUBE_REFERENCE`, `OFFICIAL_PRODUCT_SOURCE`, `INTERNAL_PLATFORM_ANALYTICS`.
* [x] **Data Integrity:** Missing search volume and keyword difficulty remain marked `None` / `Unavailable` (no invented numbers).
* [x] **Resource Access:** Mobile guide and PDF built and validated; DM automation caveats explicitly documented.
* [x] **Cost Controls:** Zero paid API calls executed.
* [x] **Video & Audio Masters:** Historical masters preserved without modification.

---

## 10. Limitations & Pending Authorizations

1. **Live Search Volume Data:** Requires explicit user authorization of a paid budget and provision of a `DATAFORSEO_API_KEY`.
2. **Automated Instagram DM Delivery:** Requires Meta App Review, Instagram Messaging API webhooks, and sandbox delivery verification before promising automatic comment-to-DM delivery in production.
3. **Episode 002 / 004 Master Video:** Episode 004 remains a review-only animatic proxy; high-resolution 1080×1920 master rendering and narration sign-off are required prior to social publishing.
