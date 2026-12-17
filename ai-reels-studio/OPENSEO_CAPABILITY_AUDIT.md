# OPENSEO CAPABILITY & DEPENDENCY AUDIT

**Target Repository:** `https://github.com/every-app/open-seo`  
**Ecosystem:** EveryApp Open Source SaaS Alternatives  
**Audit Date:** 21 November 2026  
**Auditor:** Antigravity Autonomous Studio  
**Project Integration Root:** `D:\AI Reel\ai-reels-studio`  
**Brand Identity:** **Shyam Decode** (`@shyam.decode`)  

---

## 1. Executive Summary

`every-app/open-seo` is an open-source, self-hosted search engine optimization (SEO) platform designed as a pay-as-you-go alternative to commercial SaaS suites like Semrush and Ahrefs. Instead of maintaining proprietary web crawling infrastructure or charging monthly subscription fees, OpenSEO operates as a lightweight frontend and Model Context Protocol (MCP) server that interfaces directly with **DataForSEO** APIs.

This audit evaluates OpenSEO's architecture, dependencies, security risks, cost profiles, and applicability to the **Shyam Decode** vertical tech Reel production workflow.

---

## 2. Technical Architecture & Dependencies

### Core Stack
* **Runtime & Framework:** Node.js / TypeScript, Next.js / Cloudflare Workers runtime.
* **Package Manager:** `pnpm` with frozen lockfile.
* **Database & Persistence:** SQLite / Cloudflare D1 with Drizzle ORM.
* **Data Provider:** **DataForSEO API** (HTTP REST with basic auth or API tokens).
* **Agent Integration Interface:** Model Context Protocol (MCP) server exposed at `/mcp` with Bearer token authentication.
* **Agent Skills:** 12 packaged markdown skills (distributed via `npx skills add every-app/open-seo --skill '*'`).
* **AI Research Assistant ("SAM"):** Optional conversational layer powered by OpenRouter, Anthropic, or OpenAI.
* **Deployment Options:**
  1. EveryApp Gateway (Cloudflare Workers Paid).
  2. Standalone Docker container (via GHCR prebuilt images, Coolify, Portainer, Dokploy).

---

## 3. Feature Matrix: Implemented vs. Paid vs. Offline

| Capability | Upstream Implementation | Requires DataForSEO? | Requires AI Provider? | Operates Free/Offline? | Relevance to Shyam Decode |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Seed Keyword Discovery** | `research_keywords` tool | **Yes** | No | ❌ No | **High** (Topic exploration) |
| **Search Volume & Metrics** | `get_keyword_metrics` tool | **Yes** | No | ❌ No | **Medium** (Web interest verification) |
| **Search Intent Classification**| Keyword clustering | Partial | Optional | ✅ Partial (Heuristic) | **High** (Hook & angle selection) |
| **AI Visibility Tracking** | LLM citation analysis | **Yes** | **Yes** | ❌ No | **Medium** (Checking model citations) |
| **SERP Competitor Lookups** | `get_ranked_keywords` | **Yes** | No | ❌ No | **Low** (Websites, not social video) |
| **Domain Rank Tracking** | Scheduled SERP audits | **Yes** | No | ❌ No | ❌ Irrelevant (Website-only) |
| **Backlink Profile Analysis** | `get_backlinks` | **Yes** | No | ❌ No | ❌ Irrelevant (Website-only) |
| **Technical Site Audits** | Crawl depth, Lighthouse, sitemaps | No (Local crawler) | No | ✅ Yes | ❌ Irrelevant (Website-only) |
| **Agent Skills / Prompts** | 12 Markdown workflow guides | No | No | ✅ Yes | **High** (Prompt engineering patterns) |

---

## 4. Applicability to Social Media (Instagram Reels & YouTube Shorts)

### What is Useful:
1. **Developer Problem Discovery:** Identifying authentic search queries, error patterns, and questions asked by developers around specific tools (e.g., "ChatDev vs AutoGen", "DeepSeek V3 local requirements").
2. **Search Intent Modeling:** Classifying whether audience demand is *informational* (how does it work?), *navigational* (where is the repo?), or *commercial* (how much does the API cost?).
3. **Seed Keyword Expansion:** Expanding a single technical term into high-intent variations for YouTube Shorts titles and descriptions.

### Critical Limitations & Prohibitions:
> [!CAUTION]
> **Zero Native Social Intelligence:** OpenSEO has **no** integration with Instagram Graph API, Instagram Reels Explore trends, YouTube Shorts algorithm metrics, or Facebook Reels.
> 
> * **Never conflate Google Search Volume with Instagram Reach:** Search volume from DataForSEO reflects web queries on Google/Bing. It does not reflect Instagram Reels impressions or YouTube Shorts recommendations.
> * **No Universal Trend Scores:** Google search metrics must remain strictly tagged as `GOOGLE_SEARCH` or `OPENSEO_DATAFORSEO`, never merged into an artificial "viral score".

---

## 5. Security, Cost Controls & Codex Desktop Availability

### Cost Controls & Risks
* **DataForSEO API Billing:** Calls are billed pay-per-request (~$0.05 to $0.50 per SERP or keyword list depending on priority and depth). Unattended agent invocation could rapidly deplete budget.
* **Strict Policy:** No paid DataForSEO calls are executed without explicit user authorization and budget approval. The system must operate with a mock/cached adapter when budget is `$0.00`.

### Security Guardrails
* **No Credential Exposure:** Neither `DATAFORSEO_API_KEY` nor `OPENROUTER_API_KEY` shall ever be checked into git, logged in terminal output, or written to public files.
* **No Unauthenticated Services:** No public ports or unauthenticated tunnels are opened.
* **No Remote Scripts:** No remote `curl | bash` or uninspected `npx` packages are executed.

### Codex Desktop Integration State
* OpenSEO's MCP server can theoretically be plugged into Codex Desktop via `.codex/config.json` or `mcp_servers` configuration.
* However, in the current local environment, no OpenSEO server container is active, and no DataForSEO paid account is provisioned.
* **Solution:** Create an in-tree Python research adapter within `src/distribution/` that mirrors the OpenSEO MCP schema, supports offline caching, and enforces budget gates ($0.00 ceiling).

---

## 6. Integration Verdict

OpenSEO should be integrated strictly as a **Search Research & Topic-Intelligence Adapter** within `src/distribution/`, completely decoupled from the rendering pipeline and distribution engine. It will supply structured keyword research and intent analysis to `publication.json`, while maintaining strict data provenance and zero unauthorized financial spend.
