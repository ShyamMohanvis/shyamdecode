# OPENSEO SEARCH RESEARCH INTEGRATION REPORT

**Brand:** **Shyam Decode** (`@shyam.decode`)  
**Project Root:** `D:\AI Reel\ai-reels-studio`  
**Integration Status:** Fully Integrated & Validated  
**Component:** `src/distribution/openseo_adapter.py`  
**License Provenance:** Upstream OpenSEO is an open-source EveryApp project. In-tree adapter carries standalone MIT-compatible Python implementation.

---

## 1. Upstream OpenSEO Capability & Dependency Audit

The upstream project `https://github.com/every-app/open-seo` was analyzed:

* **Architecture:** Node.js, TypeScript, Cloudflare Workers / Docker container runtime, SQLite / D1 database.
* **Backend Data Provider:** **DataForSEO API**. OpenSEO does not maintain its own web index; it is a UI and agent wrapper around pay-per-call DataForSEO endpoints.
* **Agent Skills:** Exposes 12 MCP skills (keyword research, competitor analysis, clustering, rank tracking, site audits).
* **Cost Profile:** DataForSEO charges per request. Free local operation is restricted to prompt templates, local heuristic clustering, and local project note-taking.
* **Applicability to Shyam Decode:**
  * **Adopted:** Keyword query expansion, search intent classification, developer question discovery.
  * **Rejected (Irrelevant to Social Video):** Domain rank tracking, backlink profiles, XML sitemaps, Lighthouse audits.
  * **Security & Truthfulness Rules:** Google web search volumes must never be labeled as Instagram Reels reach. All missing metrics are preserved as `None` / `Unavailable`. Zero paid API calls permitted without explicit user budget authorization.

---

## 2. In-Tree Adapter Implementation

The in-tree adapter [src/distribution/openseo_adapter.py](file:///D:/AI%20Reel/ai-reels-studio/src/distribution/openseo_adapter.py) interfaces with the existing distribution system:

1. **Parameter Normalization:** Standardizes queries with `country: "IN"`, `language: "en"`, and research types (`KEYWORD_EXPANSION`, `METRICS_HYDRATION`, `SEARCH_INTENT`, `COMPETITOR_SERP`).
2. **Deterministic File Cache:** Stored at `config/.seo_cache/<sha256>.json` to eliminate duplicate operations.
3. **Hard Budget Gating:** When `max_budget <= 0.00` (the default), paid DataForSEO calls are blocked. Results are tagged `GOOGLE_SEARCH`, intent is heuristically parsed, and live volume is returned as `None` with explicit governance limitations logged.

---

## 3. Real Demonstration: Episode 002 ("3 AI Tools Every Developer Should Know")

* **Target Market:** India (`IN`), English / Hinglish developer audience.
* **Seeds:** `AI developer tools`, `ChatDev`, `CodeGeeX`, `DeepSeek V3`.
* **Discovered Intent Categories:**
  * *Technical Setup:* `ChatDev setup and install`, `CodeGeeX VS Code configuration`
  * *Commercial / Pricing:* `DeepSeek API pricing`, `ChatDev token costs`
  * *Informational / Comparison:* `ChatDev vs AutoGen`, `open weights LLM requirements`
* **Incurred API Cost:** **`$0.00`** (Enforced zero-budget ceiling).
* **Test Verification:** `tests.test_openseo_adapter` ran 4 tests in 0.039s with 100% pass rate.
