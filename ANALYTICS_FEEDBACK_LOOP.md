# SHYAM DECODE — ANALYTICS FEEDBACK LOOP & DIAGNOSTIC SYSTEM
## Version 1.0 — Evidence-Based Iteration & Experiment Logging

**Brand:** **Shyam Decode** (`@shyam.decode`)  
**Engine Implementation:** `src/distribution/analytics.py`, `src/distribution/diagnostics.py`  
**Configuration:** `config/growth.v1.json`

---

## 1. Supported Platform Telemetry Matrix

When authorized performance analytics become available, the feedback loop processes only genuine metrics exposed by official platform interfaces.

| Metric | Instagram Reels | YouTube Shorts | Analytical Purpose |
|---|:---:|:---:|---|
| **Views / Plays** | ✅ Yes | ✅ Yes | Baseline reach and algorithmic test impressions |
| **Viewed vs. Swiped** | ❌ Unavailable | ✅ Yes | Primary measure of hook stopping power |
| **Average Watch Time** | ✅ Yes | ✅ Yes | Sustained narrative hold |
| **Retention Curves** | Limited / App | ✅ Detailed | Scene-by-scene dropoff diagnosis |
| **Shares / Sends** | ✅ Yes | ✅ Yes | Primary indicator of perceived value and utility |
| **Saves / Bookmarks** | ✅ Yes | ❌ Unavailable | Indicator of high reference/tutorial value |
| **Comments** | ✅ Yes | ✅ Yes | Community engagement and CTA trigger activity |
| **Follows Attributable** | Profile Visits | ✅ Subscriptions | Conversion efficiency of channel positioning |
| **CTA Link Deliveries** | Bio / Pinned | Pinned / Desc | Resource fulfillment success rate |

> [!IMPORTANT]
> **Data Integrity Rules:**
> 1. **Zero vs. Unknown:** Never record an unmeasured metric as `0`. Missing data is preserved strictly as `None` or `UNKNOWN`.
> 2. **Views vs. Viewers:** A view count is not unique reach. Algorithms re-serve high-retention videos to the same users.
> 3. **Age Cohort Matching:** Only compare posts within comparable age windows: **24 Hours**, **72 Hours**, and **7 Days**. Comparing a 2-day-old Reel to a 3-month-old Reel generates invalid creative conclusions.

---

## 2. Automated Diagnostic Decision Tree

The `AnalyticsDiagnostics` engine (`src/distribution/diagnostics.py`) evaluates cohort metrics against benchmarks to generate actionable hypotheses for future episodes:

```mermaid
flowchart TD
    A["Evaluate Post Metrics\n(at 72-Hour Milestone)"] --> B{"3s Retention < 65%?"}
    B -->|Yes| C["DIAGNOSIS: Hook Weakness\n• Lead with visual code result within 1.5s\n• Shorten opening premise in next script"]
    B -->|No| D{"Share Ratio < 1.5%?"}
    D -->|Yes| E["DIAGNOSIS: Low Shareability\n• Add concrete comparison matrix or takeaway\n• Clarify immediate bookmark utility"]
    D -->|No| F{"Follow Ratio < 0.5%?"}
    F -->|Yes| G["DIAGNOSIS: Weak Channel Context\n• Strengthen outro channel positioning\n• Clarify series identity in bio/pinned comment"]
    F -->|No| H{"Comment-to-Link < 20%?"}
    H -->|Yes| I["DIAGNOSIS: Resource Friction\n• Prominently feature guide link in pinned comment\n• Audit mobile readability of resource PDF"]
    H -->|No| J["HEALTHY BASELINE\n• Pacing and visual demonstration validated\n• Maintain editorial standards"]
```

### Causality & Scientific Humility Caveat
> [!CAUTION]
> **Correlation is not Causation:** Algorithmic distribution fluctuates based on audience day-of-week timing, platform-level network effects, and broader topic interest. A single metric drop does not prove a failure of visual design. Hypotheses must be tested systematically across multiple episodes. Never automatically rewrite approved or published videos based on isolated data points.

---

## 3. Creative Experimentation & Experiment Log

Every new production serves as a controlled test of a specific creative hypothesis.

### Experiment Rules:
1. **Two Cover Variants per Episode:**
   * Variant A: Structural Stack Design (topic and three tool slabs).
   * Variant B: Numbered Steps Comparison (visual step-by-step nodes).
2. **Explicit Hypotheses:** Each experiment must define its test condition and primary tracking metric before rendering.
3. **Persistent Experiment Ledger:** All experiments are logged in [config/experiments.json](file:///D:/AI%20Reel/ai-reels-studio/config/experiments.json).

### Example Experiment Entry
```json
{
  "experiment_id": "EXP-001",
  "episode_id": "ep004-open-ai-tools",
  "created_at": "2026-11-21T01:10:00Z",
  "hypothesis": "Featuring terminal code in the first 1.5 seconds improves 3s retention by >=15% over question-only titles.",
  "variant_a": "Terminal GUI first frame (visual result first)",
  "variant_b": "Question text overlay (problem first)",
  "metric_tracked": "retention_3s",
  "status": "PLANNED",
  "result": null
}
```
